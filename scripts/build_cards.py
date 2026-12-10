"""Build the SVG cards for the profile README from live GitHub data.

Run locally with `GITHUB_TOKEN=$(gh auth token) python scripts/build_cards.py`.
The workflow in .github/workflows/cards.yml runs it daily.
"""

from __future__ import annotations

import io
import json
import os
import urllib.request
from datetime import date, datetime, timedelta
from html import escape
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

LOGIN = "kevmtbui"
OUT = Path(__file__).resolve().parent.parent / "assets"

# Repo descriptions on GitHub are empty, so the taglines live here.
FEATURED = {
    "nba-projection-model": "NBA projection engine",
    "MockMate": "AI mock interviews with voice and feedback",
    "kevmtbui.github.io": "Portfolio where commits become shots",
    "portable-pi-photobooth": "Raspberry Pi booth that prints on thermal paper",
    "Growfolio": "LSTM + Gemini investing Chrome extension",
    "DeProductify": "Anti-productivity agent: OCR + Gemini",
}

# Languages that come from generated or vendored files, not code I wrote.
IGNORED_LANGS = {"TeX", "Roff", "ShaderLab", "HLSL", "Batchfile", "Procfile", "Dockerfile"}

BG = "#0d1117"
LINE = "#30363d"
TEXT = "#e6edf3"
MUTED = "#8b949e"
ACCENT = "#58a6ff"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"

QUERY = """
query($login: String!) {
  user(login: $login) {
    avatarUrl(size: 256)
    followers { totalCount }
    contributionsCollection {
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
    }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false) {
      totalCount
      nodes {
        name stargazerCount createdAt pushedAt
        primaryLanguage { name color }
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } }
      }
    }
  }
}
"""


def gql(query: str, **variables) -> dict:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as resp:
        body = json.load(resp)
    if "errors" in body:
        raise RuntimeError(body["errors"])
    return body["data"]


def svg(w: int, h: int, body: str, label: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">
<style>text {{ font-family: {MONO}; fill: {TEXT}; }} .m {{ fill: {MUTED}; }}</style>
<rect width="{w}" height="{h}" rx="6" fill="{BG}"/>
{body}
</svg>
"""


def lang_of(repo: dict) -> dict:
    return repo["primaryLanguage"] or {"name": "", "color": MUTED}


# ---------- hero ----------

FONTS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "/System/Library/Fonts/Menlo.ttc",
]


def ascii_wordmark(word: str, x: float, y: float, cell: float = 6.6) -> str:
    """Rasterize the word and redraw every lit pixel as a '#'."""
    font = next(
        (ImageFont.truetype(f, 18, index=1 if f.endswith(".ttc") else 0) for f in FONTS if os.path.exists(f)),
        ImageFont.load_default(),
    )
    l, t, r, b = font.getbbox(word)
    img = Image.new("L", (r - l + 2, b - t + 2))
    ImageDraw.Draw(img).text((1 - l, 1 - t), word, font=font, fill=255)
    rows = [
        line for j in range(img.height)
        if (line := "".join("#" if img.getpixel((i, j)) > 110 else " " for i in range(img.width))).strip()
    ]
    return "".join(
        f'<text x="{x}" y="{y + j * cell * 1.2:.1f}" font-size="{cell / .6:.1f}" '
        f'textLength="{len(line) * cell:.0f}" xml:space="preserve">{escape(line)}</text>'
        for j, line in enumerate(rows)
    )


def ascii_portrait(url: str, cx: float, cy: float, size: float, cols: int = 48, rows: int = 28) -> str:
    """Grayscale ASCII version of the avatar, clipped to a circle."""
    with urllib.request.urlopen(url) as resp:
        img = Image.open(io.BytesIO(resp.read())).convert("L")
    img = ImageOps.autocontrast(img.resize((cols, rows), Image.LANCZOS), cutoff=2)
    ramp = " .:-=+*#%@"
    cw, ch = size / cols, size / rows
    out = []
    for y in range(rows):
        line = ""
        for x in range(cols):
            dx, dy = (x + .5) / cols - .5, (y + .5) / rows - .5
            line += " " if dx * dx + dy * dy > .25 else ramp[min(9, img.getpixel((x, y)) * 10 // 256)]
        out.append(
            f'<text x="{cx - size / 2:.1f}" y="{cy - size / 2 + (y + 1) * ch:.1f}" font-size="{cw / .6:.1f}" '
            f'textLength="{size:.0f}" xml:space="preserve" class="m">{escape(line)}</text>'
        )
    return "".join(out)


def hero(user: dict, stats: list[tuple[str, int]], langs: list[str]) -> str:
    w, h = 1200, 440
    stat_w = (w - 80) / len(stats)
    stats_svg = "".join(
        f'<text x="{40 + i * stat_w:.0f}" y="392" font-size="30">{v:,}</text>'
        f'<text x="{40 + i * stat_w:.0f}" y="414" font-size="12" class="m">{escape(k)}</text>'
        for i, (k, v) in enumerate(stats)
    )
    body = f"""
<text x="40" y="70" font-size="14" class="m">Hello, I'm</text>
{ascii_wordmark(LOGIN, 40, 102)}
<text x="40" y="250" font-size="20">Python / C++ / JavaScript / SQL</text>
<text x="40" y="280" font-size="14" class="m">Math @ University of Toronto · seeking SWE internships</text>
<line x1="40" y1="340" x2="{w - 40}" y2="340" stroke="{LINE}"/>
{stats_svg}
{ascii_portrait(user["avatarUrl"], 950, 175, 270)}
"""
    return svg(w, h, body, f"{LOGIN} profile header")


# ---------- focus ----------

CURRENT = "nba-projection-model"
CURRENT_STATUS = "Testing and tuning the model"
CURRENT_POINTS = [
    ("Data", "Daily ETL of 2023-26 play-by-play into Parquet, queried with DuckDB + Polars"),
    ("Model", "Leakage-safe features + seeded Monte Carlo sim of minutes and box scores"),
    ("Tests", "235 pytest tests, 85% coverage, every pick forward-tested on a daily ledger"),
    ("Now", "Testing the projections and adjusting the model"),
]


def focus(repos: dict) -> str:
    r, w, h = repos[CURRENT], 1200, 220
    rows = "".join(
        f'<text x="40" y="{108 + i * 26}" font-size="13" style="fill:{ACCENT}">{escape(k)}</text>'
        f'<text x="140" y="{108 + i * 26}" font-size="13">{escape(v)}</text>'
        for i, (k, v) in enumerate(CURRENT_POINTS)
    )
    body = (
        f'<text x="40" y="50" font-size="22">{escape(CURRENT)}</text>'
        f'<text x="{w - 40}" y="49" font-size="13" text-anchor="end" style="fill:#3fb950">● {escape(CURRENT_STATUS.lower())}</text>'
        f'<text x="40" y="74" font-size="13" class="m">{escape(FEATURED[CURRENT])} · Python, SQL, pytest · updated {r["pushedAt"][:10]}</text>'
        f'<line x1="40" y1="88" x2="{w - 40}" y2="88" stroke="{LINE}"/>'
        + rows
    )
    return svg(w, h, body, f"Currently building {CURRENT}")


# ---------- languages ----------

def languages(repos: list[dict]) -> tuple[str, list[str]]:
    # Each repo counts equally, so one huge generated file can't dominate.
    share: dict[str, float] = {}
    color: dict[str, str] = {}
    counted = 0
    for r in repos:
        edges = [e for e in r["languages"]["edges"] if e["node"]["name"] not in IGNORED_LANGS]
        total = sum(e["size"] for e in edges)
        if not total:
            continue
        counted += 1
        for e in edges:
            n = e["node"]["name"]
            share[n] = share.get(n, 0) + e["size"] / total
            color[n] = e["node"]["color"] or MUTED
    top = [(n, s / counted) for n, s in sorted(share.items(), key=lambda kv: -kv[1]) if s / counted >= .01][:8]

    w = 1200
    colw = (w - 80) / 4
    h = 40 + 64 * ((len(top) + 3) // 4)
    items = []
    for i, (n, pct) in enumerate(top):
        x, y = 40 + (i % 4) * colw, 50 + (i // 4) * 64
        items.append(
            f'<text x="{x:.0f}" y="{y}" font-size="15">{escape(n)}</text>'
            f'<text x="{x + colw - 40:.0f}" y="{y}" font-size="13" class="m" text-anchor="end">{pct:.0%}</text>'
            f'<rect x="{x:.0f}" y="{y + 12}" width="{colw - 40:.0f}" height="4" rx="2" fill="{LINE}"/>'
            f'<rect x="{x:.0f}" y="{y + 12}" width="{max((colw - 40) * pct, 4):.0f}" height="4" rx="2" fill="{color[n]}"/>'
        )
    return svg(w, h, "".join(items), "Languages, average share per repo"), [n for n, _ in top[:3]]


# ---------- timeline ----------

def timeline(repos: dict) -> str:
    feat = sorted((repos[n] for n in FEATURED if n in repos), key=lambda r: r["createdAt"])
    w, h, y = 1200, 200, 100
    step = (w - 280) / max(1, len(feat) - 1)
    nodes = []
    for i, r in enumerate(feat):
        x, lang = 140 + i * step, lang_of(r)
        when = datetime.fromisoformat(r["createdAt"].replace("Z", "+00:00")).strftime("%b %Y")
        ty = y - 52 if i % 2 == 0 else y + 34
        nodes.append(
            f'<circle cx="{x:.0f}" cy="{y}" r="6" fill="{lang["color"]}"/>'
            f'<text x="{x:.0f}" y="{ty}" font-size="11" class="m" text-anchor="middle">{when}</text>'
            f'<text x="{x:.0f}" y="{ty + 20}" font-size="14" text-anchor="middle">{escape(r["name"])}</text>'
        )
    body = f'<line x1="60" y1="{y}" x2="{w - 60}" y2="{y}" stroke="{LINE}"/>' + "".join(nodes)
    return svg(w, h, body, "Featured projects, oldest to newest")


# ---------- momentum: last 30 days ----------

def momentum(user: dict) -> str:
    counts = {
        d["date"]: d["contributionCount"]
        for wk in user["contributionsCollection"]["contributionCalendar"]["weeks"]
        for d in wk["contributionDays"]
    }
    today = max(date.fromisoformat(d) for d in counts)
    days = [(today - timedelta(days=i)) for i in range(29, -1, -1)]
    vals = [counts.get(d.isoformat(), 0) for d in days]
    total, active = sum(vals), sum(1 for v in vals if v)
    streak = 0
    for v in reversed(vals):
        if not v:
            break
        streak += 1

    w, h = 1200, 260
    stats = [("contributions, last 30 days", total), ("active days", active), ("current streak", streak), ("best day", max(vals))]
    stat_w = (w - 80) / len(stats)
    top = "".join(
        f'<text x="{40 + i * stat_w:.0f}" y="56" font-size="28">{v}</text>'
        f'<text x="{40 + i * stat_w:.0f}" y="78" font-size="12" class="m">{escape(k)}</text>'
        for i, (k, v) in enumerate(stats)
    )
    peak, base, bw = max(1, max(vals)), 220, (w - 80) / len(days)
    bars = []
    for i, (d, v) in enumerate(zip(days, vals)):
        x, bh = 40 + i * bw, max(2, 105 * v / peak)
        bars.append(
            f'<rect x="{x + 3:.1f}" y="{base - bh:.1f}" width="{bw - 6:.1f}" height="{bh:.1f}" rx="2" '
            f'fill="{ACCENT if v else LINE}"><title>{d:%b %d}: {v}</title></rect>'
        )
        if (len(days) - 1 - i) % 7 == 0:
            bars.append(f'<text x="{x + bw / 2:.0f}" y="{base + 20}" font-size="11" class="m" text-anchor="middle">{d:%b %d}</text>')
    return svg(w, h, top + "".join(bars), "Contributions over the last 30 days")


def main() -> None:
    user = gql(QUERY, login=LOGIN)["user"]
    repo_list = user["repositories"]["nodes"]
    repos = {r["name"]: r for r in repo_list}
    stats = [
        ("repositories", user["repositories"]["totalCount"]),
        ("stars", sum(r["stargazerCount"] for r in repo_list)),
        ("contributions this year", user["contributionsCollection"]["contributionCalendar"]["totalContributions"]),
        ("followers", user["followers"]["totalCount"]),
    ]
    OUT.mkdir(exist_ok=True)
    lang_svg, top_langs = languages(repo_list)
    (OUT / "hero.svg").write_text(hero(user, stats, top_langs))
    (OUT / "focus.svg").write_text(focus(repos))
    (OUT / "languages.svg").write_text(lang_svg)
    (OUT / "timeline.svg").write_text(timeline(repos))
    (OUT / "momentum.svg").write_text(momentum(user))
    print("cards written:", ", ".join(sorted(p.name for p in OUT.glob("*.svg"))))


if __name__ == "__main__":
    main()

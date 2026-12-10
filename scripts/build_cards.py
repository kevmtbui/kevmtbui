"""Build the SVG cards for the profile README from live GitHub data.

Run locally with `GITHUB_TOKEN=$(gh auth token) python scripts/build_cards.py`.
The workflow in .github/workflows/cards.yml runs it daily.
"""

from __future__ import annotations

import json
import os
import re
import textwrap
import urllib.request
from datetime import date, datetime, timedelta, timezone
from html import escape
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

LOGIN = "kevmtbui"
OUT = Path(__file__).resolve().parent.parent / "assets"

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
    contributionsCollection {
      contributionYears
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
    }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false) {
      totalCount
      nodes {
        name pushedAt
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


def all_time_contributions(years: list[int]) -> int:
    """Sum the contribution calendar for every year the account has been active."""
    parts = " ".join(
        f'y{y}: contributionsCollection(from: "{y}-01-01T00:00:00Z", to: "{y}-12-31T23:59:59Z") '
        "{ contributionCalendar { totalContributions } }"
        for y in years
    )
    data = gql(f"query($login: String!) {{ user(login: $login) {{ {parts} }} }}", login=LOGIN)["user"]
    return sum(v["contributionCalendar"]["totalContributions"] for v in data.values())


def svg(w: int, h: int, body: str, label: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">
<style>text {{ font-family: {MONO}; fill: {TEXT}; }} .m {{ fill: {MUTED}; }}</style>
<rect width="{w}" height="{h}" rx="6" fill="{BG}"/>
{body}
</svg>
"""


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


def hero(stats: list[tuple[str, int]]) -> str:
    w, h = 1200, 500
    stats_svg = "".join(
        f'<text x="{40 + i * 200}" y="450" font-size="40">{v:,}</text>'
        f'<text x="{40 + i * 200}" y="478" font-size="18" class="m">{escape(k)}</text>'
        for i, (k, v) in enumerate(stats)
    )
    body = f"""
<text x="40" y="66" font-size="23">Hello, I'm</text>
{ascii_wordmark(LOGIN, 40, 116, cell=9)}
<text x="40" y="326" font-size="28">Python / C++ / JavaScript / SQL</text>
<text x="40" y="370" font-size="23" style="fill:#b1bac4">Math @ University of Toronto</text>
{stats_svg}
"""
    return svg(w, h, body, f"{LOGIN} profile header")


# ---------- focus ----------

CURRENT = "nba-projection-model"
CURRENT_STATUS = "testing and tuning"
CURRENT_POINTS = [
    ("Data", "Daily ETL of NBA play-by-play into Parquet, DuckDB + Polars"),
    ("Model", "Leakage-safe features + a seeded Monte Carlo simulator"),
    ("Tests", "235 pytest tests, 85% coverage, picks graded daily"),
]
CURRENT_NOTE = (
    "Right now it's all the NBA model: running its projections against real "
    "results and adjusting the model based on what I find."
)


def focus(repos: dict) -> str:
    r, w = repos[CURRENT], 1000
    rows = "".join(
        f'<text x="40" y="{150 + i * 36}" font-size="19" style="fill:{ACCENT}">{escape(k)}</text>'
        f'<text x="140" y="{150 + i * 36}" font-size="19">{escape(v)}</text>'
        for i, (k, v) in enumerate(CURRENT_POINTS)
    )
    note_y = 150 + len(CURRENT_POINTS) * 36 + 30
    note = "".join(
        f'<text x="40" y="{note_y + i * 30}" font-size="19" class="m">{escape(line)}</text>'
        for i, line in enumerate(textwrap.wrap(CURRENT_NOTE, 80))
    )
    h = note_y + 30 * len(textwrap.wrap(CURRENT_NOTE, 80)) + 10
    body = (
        f'<text x="40" y="60" font-size="30">{escape(CURRENT)}</text>'
        f'<text x="{w - 40}" y="58" font-size="17" text-anchor="end" style="fill:#3fb950">● {escape(CURRENT_STATUS)}</text>'
        f'<text x="40" y="92" font-size="17" class="m">NBA projection engine · Python, SQL, pytest · updated {r["pushedAt"][:10]}</text>'
        f'<line x1="40" y1="112" x2="{w - 40}" y2="112" stroke="{LINE}"/>'
        + rows
        + f'<line x1="40" y1="{note_y - 32}" x2="{w - 40}" y2="{note_y - 32}" stroke="{LINE}"/>'
        + note
    )
    return svg(w, h, body, f"Currently building {CURRENT}")


# ---------- languages ----------

def languages(repos: list[dict]) -> str:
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

    w, cols = 1000, 3
    colw = (w - 80) / cols
    h = 50 + 80 * ((len(top) + cols - 1) // cols)
    items = []
    for i, (n, pct) in enumerate(top):
        x, y = 40 + (i % cols) * colw, 60 + (i // cols) * 80
        items.append(
            f'<text x="{x:.0f}" y="{y}" font-size="21">{escape(n)}</text>'
            f'<text x="{x + colw - 40:.0f}" y="{y}" font-size="19" class="m" text-anchor="end">{pct:.0%}</text>'
            f'<rect x="{x:.0f}" y="{y + 14}" width="{colw - 40:.0f}" height="7" rx="3.5" fill="{LINE}"/>'
            f'<rect x="{x:.0f}" y="{y + 14}" width="{max((colw - 40) * pct, 7):.0f}" height="7" rx="3.5" fill="{color[n]}"/>'
        )
    return svg(w, h, "".join(items), "Languages, average share per repo")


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


# Links drawn in the header's font and scale. Each is placed at width = w / 1200
# of the README so it lines up with the header card (see README.md).
LINKS = [("link-portfolio.svg", "Portfolio", 40, 205, True), ("link-linkedin.svg", "LinkedIn", 0, 120, False)]


def link_svg(text: str, x: int, w: int, dot: bool) -> str:
    sep = f'<tspan class="m"> ·</tspan>' if dot else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="40" viewBox="0 0 {w} 40" role="img" aria-label="{escape(text)}">'
        f'<style>text {{ font-family: {MONO}; font-size: 23px; }} .m {{ fill: {MUTED}; }}</style>'
        f'<text x="{x}" y="27" fill="{ACCENT}">{escape(text)}{sep}</text></svg>\n'
    )


def main() -> None:
    user = gql(QUERY, login=LOGIN)["user"]
    repo_list = user["repositories"]["nodes"]
    repos = {r["name"]: r for r in repo_list}
    stats = [
        ("repositories", user["repositories"]["totalCount"]),
        ("total contributions", all_time_contributions(user["contributionsCollection"]["contributionYears"])),
    ]
    OUT.mkdir(exist_ok=True)
    (OUT / "hero.svg").write_text(hero(stats))
    (OUT / "focus.svg").write_text(focus(repos))
    (OUT / "languages.svg").write_text(languages(repo_list))
    (OUT / "momentum.svg").write_text(momentum(user))
    for name, text, x, w, dot in LINKS:
        (OUT / name).write_text(link_svg(text, x, w, dot))
    # Version the image links so GitHub's image cache picks up new cards.
    readme = OUT.parent / "README.md"
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M")
    readme.write_text(re.sub(r'(src="assets/[\w-]+\.svg)(\?v=\w+)?"', rf'\1?v={stamp}"', readme.read_text()))
    print("cards written:", ", ".join(sorted(p.name for p in OUT.glob("*.svg"))))


if __name__ == "__main__":
    main()

"""Build the animated SVG cards for the profile README from live GitHub data.

Run locally with `GITHUB_TOKEN=$(gh auth token) python scripts/build_cards.py`.
The workflow in .github/workflows/cards.yml runs it daily.
"""

from __future__ import annotations

import io
import json
import math
import os
import urllib.request
from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

LOGIN = "kevmtbui"
OUT = Path(__file__).resolve().parent.parent / "assets"

# Repo descriptions on GitHub are empty, so the taglines live here.
FEATURED = {
    "nba-projection-model": "NBA game projections on a DuckDB lakehouse",
    "MockMate": "AI mock interviews with voice and feedback",
    "kevmtbui.github.io": "Portfolio where commits become shots",
    "portable-pi-photobooth": "Raspberry Pi booth that prints on thermal paper",
    "Growfolio": "LSTM + Gemini investing Chrome extension",
    "DeProductify": "Anti-productivity agent: OCR + Gemini",
}

# Languages that come from generated or vendored files, not code I wrote.
IGNORED_LANGS = {"TeX", "Roff", "ShaderLab", "HLSL", "Batchfile", "Procfile", "Dockerfile"}

BG = "#0a0f1c"
PANEL = "#0d1424"
GRID = "#16203a"
LINE = "#26324f"
TEXT = "#e6edf7"
MUTED = "#8b98b5"
ACCENT = "#6aa6ff"
ACCENT2 = "#a78bfa"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"


def gql(query: str, **variables) -> dict:
    token = os.environ["GITHUB_TOKEN"]
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as resp:
        body = json.load(resp)
    if "errors" in body:
        raise RuntimeError(body["errors"])
    return body["data"]


QUERY = """
query($login: String!) {
  user(login: $login) {
    login name avatarUrl(size: 256)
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


# ---------- shared pieces ----------

def frame(w: int, h: int, body: str, label: str, title: str | None = None) -> str:
    head = ""
    if title:
        head = (
            f'<text x="40" y="52" class="lbl">{escape(label.upper())}</text>'
            f'<text x="40" y="86" class="ttl">{escape(title)}</text>'
            f'<line x1="40" y1="108" x2="{w - 40}" y2="108" stroke="{LINE}" stroke-dasharray="6 6"/>'
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title or label)}">
<style>
  text {{ font-family: {MONO}; fill: {TEXT}; }}
  .lbl {{ font-size: 12px; letter-spacing: 3px; fill: {MUTED}; }}
  .ttl {{ font-size: 24px; }}
  .muted {{ fill: {MUTED}; }}
  .fade {{ opacity: 0; animation: fade .8s ease-out forwards; }}
  @keyframes fade {{ to {{ opacity: 1; }} }}
  @keyframes spin {{ to {{ transform: rotate(360deg); }} }}
  @keyframes pulse {{ 0%,100% {{ opacity: .35; }} 50% {{ opacity: 1; }} }}
  @keyframes grow {{ from {{ transform: scaleY(0); }} to {{ transform: scaleY(1); }} }}
  @keyframes growx {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
  @keyframes dash {{ to {{ stroke-dashoffset: -24; }} }}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; opacity: 1 !important; }} }}
</style>
<defs>
  <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">
    <path d="M32 0H0V32" fill="none" stroke="{GRID}" stroke-width="1"/>
  </pattern>
</defs>
<rect width="{w}" height="{h}" rx="18" fill="{BG}"/>
<rect width="{w}" height="{h}" rx="18" fill="url(#grid)" opacity=".55"/>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="18" fill="none" stroke="{LINE}"/>
{head}
{body}
</svg>
"""


def delay(i: int, step: float = 0.12, start: float = 0.0) -> str:
    return f'style="animation-delay:{start + i * step:.2f}s"'


# ---------- hero ----------

FONTS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "/System/Library/Fonts/Menlo.ttc",
    "/System/Library/Fonts/Supplemental/Courier New Bold.ttf",
]


def ascii_wordmark(word: str, x: float, y: float, cell: float = 6.6) -> str:
    """Rasterize the word and redraw every lit pixel as a '#'."""
    for f in FONTS:
        if os.path.exists(f):
            font = ImageFont.truetype(f, 18, index=1 if f.endswith(".ttc") else 0)
            break
    else:
        font = ImageFont.load_default()
    l, t, r, b = font.getbbox(word)
    img = Image.new("L", (r - l + 2, b - t + 2))
    ImageDraw.Draw(img).text((1 - l, 1 - t), word, font=font, fill=255)
    rows = []
    for j in range(img.height):
        line = "".join("#" if img.getpixel((i, j)) > 110 else " " for i in range(img.width))
        if line.strip():
            rows.append(line)
    out = []
    for j, line in enumerate(rows):
        out.append(
            f'<text x="{x}" y="{y + j * cell * 1.2:.1f}" font-size="{cell / .6:.1f}" textLength="{len(line) * cell:.0f}" '
            f'xml:space="preserve" class="fade" {delay(j, .04, .4)}>{escape(line)}</text>'
        )
    return "".join(out)


RAMP = " .:-=+*#%@"


def ascii_portrait(avatar_url: str, cols: int = 52, rows: int = 30) -> list[list[tuple[str, str]]]:
    with urllib.request.urlopen(avatar_url) as resp:
        img = Image.open(io.BytesIO(resp.read())).convert("RGB")
    img = ImageOps.autocontrast(img.resize((cols, rows), Image.LANCZOS), cutoff=2)
    grid = []
    for y in range(rows):
        row = []
        for x in range(cols):
            # Keep only cells inside the circle.
            dx, dy = (x + .5) / cols - .5, (y + .5) / rows - .5
            if dx * dx + dy * dy > .25:
                row.append((" ", ""))
                continue
            r, g, b = img.getpixel((x, y))
            lum = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255
            ch = RAMP[min(len(RAMP) - 1, int(lum * len(RAMP)))]
            # Lift dark tones so they read on navy; quantize to keep the SVG small.
            q = lambda c: min(255, int((c * .7 + 70) // 24 * 24))
            row.append((ch, f"#{q(r):02x}{q(g):02x}{q(b):02x}"))
        grid.append(row)
    return grid


def hero(user: dict, stats: list[tuple[str, int]], langs: list[str]) -> str:
    w, h = 1200, 620
    cx, cy, rad = 905, 290, 205
    portrait = ascii_portrait(user["avatarUrl"])
    cols, rows = len(portrait[0]), len(portrait)
    cw, ch = 2 * rad * .92 / cols, 2 * rad * .92 / rows
    x0, y0 = cx - cols * cw / 2, cy - rows * ch / 2

    lines = []
    for y, row in enumerate(portrait):
        spans = []
        for x, (c, color) in enumerate(row):
            if c == " ":
                continue
            spans.append(f'<tspan x="{x0 + x * cw:.1f}" fill="{color}">{escape(c)}</tspan>')
        if spans:
            lines.append(
                f'<text y="{y0 + (y + 1) * ch:.1f}" font-size="{ch * 1.05:.1f}" class="fade" '
                f'{delay(y, .05, .6)}>{"".join(spans)}</text>'
            )

    stat_w = (w - 80) / len(stats)
    stat_svg = "".join(
        f'<g class="fade" {delay(i, .15, 1.6)}>'
        f'<text x="{40 + i * stat_w:.0f}" y="548" class="lbl">{escape(k.upper())}</text>'
        f'<text x="{40 + i * stat_w:.0f}" y="590" font-size="34">{v:,}</text>'
        f'<circle cx="{40 + (i + 1) * stat_w - 30:.0f}" cy="544" r="4" fill="{ACCENT}" '
        f'style="animation:pulse 2.4s {i * .3:.1f}s infinite"/></g>'
        for i, (k, v) in enumerate(stats)
    )

    body = f"""
<defs>
  <pattern id="hash" width="9" height="11" patternUnits="userSpaceOnUse">
    <rect width="9" height="11" fill="{BG}"/>
    <text x="0" y="9" font-size="11" fill="{TEXT}" font-family="{MONO}">#</text>
  </pattern>
  <radialGradient id="glow"><stop offset="0" stop-color="#1b2d55" stop-opacity=".9"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></radialGradient>
</defs>
<text x="40" y="52" class="lbl">{escape(LOGIN.upper())} / PROFILE</text>
<text x="{w - 40}" y="52" class="lbl" text-anchor="end">@{escape(LOGIN)}</text>
<text x="40" y="150" class="lbl fade" style="fill:{ACCENT};animation-delay:.2s">HELLO, WORLD. I'M</text>
{ascii_wordmark(LOGIN, 40, 185)}
<text x="40" y="345" font-size="22" class="fade" style="animation-delay:.9s">{escape(" / ".join(langs))}</text>
<text x="40" y="380" font-size="15" class="muted fade" style="animation-delay:1.1s">Data pipelines, AI apps and hardware side quests</text>
<text x="40" y="410" font-size="15" class="fade" style="fill:{ACCENT};animation-delay:1.3s">kevmtbui.github.io<tspan style="animation:pulse 1s infinite">_</tspan></text>

<circle cx="{cx}" cy="{cy}" r="{rad + 30}" fill="url(#glow)"/>
<circle cx="{cx}" cy="{cy}" r="{rad + 8}" fill="none" stroke="{LINE}"/>
<g style="transform-origin:{cx}px {cy}px;animation:spin 40s linear infinite">
  <circle cx="{cx}" cy="{cy}" r="{rad + 22}" fill="none" stroke="{ACCENT}" stroke-width="2" stroke-dasharray="140 90 40 230" opacity=".7"/>
</g>
<g style="transform-origin:{cx}px {cy}px;animation:spin 26s linear infinite reverse">
  <circle cx="{cx}" cy="{cy}" r="{rad + 14}" fill="none" stroke="{ACCENT2}" stroke-width="1.5" stroke-dasharray="60 160 110 300" opacity=".6"/>
</g>
{"".join(lines)}

<line x1="40" y1="505" x2="{w - 40}" y2="505" stroke="{LINE}"/>
{stat_svg}
"""
    return frame(w, h, body, "profile")


# ---------- focus ----------

def focus(repos: dict) -> str:
    w, h = 1200, 300
    colw = (w - 80) / 3
    items = []
    recent = sorted((n for n in FEATURED if n in repos), key=lambda n: repos[n]["pushedAt"], reverse=True)[:3]
    for i, name in enumerate(recent):
        r = repos[name]
        x = 40 + i * colw
        lang = r["primaryLanguage"] or {"name": "", "color": ACCENT}
        items.append(f"""<g class="fade" {delay(i, .25, .3)}>
  <text x="{x:.0f}" y="166" font-size="34" style="fill:{ACCENT}">{i + 1:02d}</text>
  <line x1="{x:.0f}" y1="186" x2="{x + colw - 40:.0f}" y2="186" stroke="{LINE}"/>
  <text x="{x:.0f}" y="220" font-size="17">{escape(name)}</text>
  <text x="{x:.0f}" y="246" font-size="12.5" class="muted">{escape(FEATURED[name])}</text>
  <circle cx="{x + 5:.0f}" cy="268" r="5" fill="{lang["color"]}"/>
  <text x="{x + 16:.0f}" y="272" font-size="12" class="muted">{escape(lang["name"])} · last push {r["pushedAt"][:10]}</text>
</g>""")
    return frame(w, h, "".join(items), "current focus", "What I'm building now")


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
            color[n] = e["node"]["color"] or ACCENT
    top = [kv for kv in sorted(share.items(), key=lambda kv: -kv[1]) if kv[1] / counted >= .01][:8]
    w, h = 1200, 120 + 70 * math.ceil(len(top) / 4) + 30
    colw = (w - 80) / 4
    items = []
    for i, (n, s) in enumerate(top):
        x, y = 40 + (i % 4) * colw, 150 + (i // 4) * 70
        pct = s / counted
        bar = (colw - 40) * pct
        items.append(f"""<g class="fade" {delay(i, .1, .3)}>
  <circle cx="{x + 6:.0f}" cy="{y - 5}" r="6" fill="{color[n]}"/>
  <text x="{x + 20:.0f}" y="{y}" font-size="15">{escape(n)}</text>
  <text x="{x:.0f}" y="{y + 22}" font-size="11.5" class="muted">{pct:.0%} avg share per repo</text>
  <rect x="{x:.0f}" y="{y + 32}" width="{colw - 40:.0f}" height="3" rx="1.5" fill="{LINE}"/>
  <rect x="{x:.0f}" y="{y + 32}" width="{max(bar, 3):.0f}" height="3" rx="1.5" fill="{color[n]}" style="transform-origin:{x:.0f}px 0;animation:growx 1.2s {.5 + i * .1:.1f}s both ease-out"/>
</g>""")
    return frame(w, h, "".join(items), "technology spectrum", "The tools behind the work"), [n for n, _ in top[:3]]


# ---------- timeline ----------

def timeline(repos: dict) -> str:
    feat = sorted((repos[n] for n in FEATURED if n in repos), key=lambda r: r["createdAt"])
    w, h = 1200, 390
    y = 240
    step = (w - 280) / max(1, len(feat) - 1)
    nodes = []
    for i, r in enumerate(feat):
        x = 140 + i * step
        up = i % 2 == 0
        lang = r["primaryLanguage"] or {"name": "", "color": ACCENT}
        date = datetime.fromisoformat(r["createdAt"].replace("Z", "+00:00")).strftime("%b %Y")
        ty = y - 92 if up else y + 50
        nodes.append(f"""<g class="fade" {delay(i, .25, .4)}>
  <circle cx="{x:.0f}" cy="{y}" r="20" fill="none" stroke="{lang["color"]}" opacity=".35" style="transform-origin:{x:.0f}px {y}px;animation:pulse 3s {i * .4:.1f}s infinite"/>
  <circle cx="{x:.0f}" cy="{y}" r="9" fill="{lang["color"]}"/>
  <text x="{x:.0f}" y="{ty}" font-size="11" class="muted" text-anchor="middle">{date}</text>
  <text x="{x:.0f}" y="{ty + 22}" font-size="15" text-anchor="middle">{escape(r["name"])}</text>
  <text x="{x:.0f}" y="{ty + 40}" font-size="11" text-anchor="middle" style="fill:{lang["color"]}">{escape(lang["name"])} · ★ {r["stargazerCount"]}</text>
</g>""")
    body = (
        f'<line x1="60" y1="{y}" x2="{w - 60}" y2="{y}" stroke="{ACCENT}" stroke-width="1.5" '
        f'stroke-dasharray="6 6" opacity=".6" style="animation:dash 1.2s linear infinite"/>'
        + "".join(nodes)
        + f'<text x="40" y="{h - 24}" font-size="11.5" class="muted">{len(feat)} featured projects · oldest to newest</text>'
    )
    return frame(w, h, body, "project launch sequence", "Where the work went")


# ---------- momentum ----------

def momentum(user: dict, stats: list[tuple[str, int]]) -> str:
    days = [d for wk in user["contributionsCollection"]["contributionCalendar"]["weeks"] for d in wk["contributionDays"]]
    now = datetime.now(timezone.utc)
    months = []
    for back in range(11, -1, -1):
        m = (now.replace(day=1) - timedelta(days=back * 30)).strftime("%Y-%m")
        if not months or months[-1][0] != m:
            months.append((m, 0))
    totals = dict(months)
    for d in days:
        if d["date"][:7] in totals:
            totals[d["date"][:7]] += d["contributionCount"]
    months = list(totals.items())[-12:]

    w, h = 1200, 400
    stat_w = (w - 80) / len(stats)
    top = "".join(
        f'<g class="fade" {delay(i, .15, .3)}><text x="{40 + i * stat_w:.0f}" y="166" font-size="34">{v:,}</text>'
        f'<text x="{40 + i * stat_w:.0f}" y="190" class="lbl">{escape(k.upper())}</text></g>'
        for i, (k, v) in enumerate(stats)
    )
    peak = max(1, max(v for _, v in months))
    bw = (w - 80) / len(months)
    base = 355
    bars = []
    for i, (m, v) in enumerate(months):
        x = 40 + i * bw
        bh = 110 * v / peak
        label = datetime.strptime(m, "%Y-%m").strftime("%b")
        bars.append(
            f'<rect x="{x + 8:.0f}" y="{base - max(bh, 2):.1f}" width="{bw - 16:.0f}" height="{max(bh, 2):.1f}" rx="3" '
            f'fill="{ACCENT if v else LINE}" opacity="{.35 + .65 * v / peak:.2f}" '
            f'style="transform-origin:0 {base}px;animation:grow .9s {.6 + i * .06:.2f}s both ease-out"/>'
            f'<text x="{x + bw / 2:.0f}" y="{base + 20}" font-size="11" class="muted" text-anchor="middle">{label}</text>'
            + (f'<text x="{x + bw / 2:.0f}" y="{base - bh - 8:.0f}" font-size="11" text-anchor="middle" class="fade" {delay(i, .06, 1.2)}>{v}</text>' if v else "")
        )
    return frame(w, h, top + "".join(bars), "profile signal", "Momentum, made visible")


def main() -> None:
    user = gql(QUERY, login=LOGIN)["user"]
    repo_list = user["repositories"]["nodes"]
    repos = {r["name"]: r for r in repo_list}
    stats = [
        ("repositories", user["repositories"]["totalCount"]),
        ("stars", sum(r["stargazerCount"] for r in repo_list)),
        ("contributions", user["contributionsCollection"]["contributionCalendar"]["totalContributions"]),
        ("followers", user["followers"]["totalCount"]),
    ]
    OUT.mkdir(exist_ok=True)
    lang_svg, top_langs = languages(repo_list)
    (OUT / "hero.svg").write_text(hero(user, stats, top_langs))
    (OUT / "focus.svg").write_text(focus(repos))
    (OUT / "languages.svg").write_text(lang_svg)
    (OUT / "timeline.svg").write_text(timeline(repos))
    (OUT / "momentum.svg").write_text(momentum(user, stats))
    print("cards written:", ", ".join(sorted(p.name for p in OUT.glob("*.svg"))))


if __name__ == "__main__":
    main()

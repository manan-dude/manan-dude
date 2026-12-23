"""Prints today's night edition of The Build Times from live GitHub data.

Standard library only. Stories live in edition.json; run `python press/print.py` to preview.
"""
import base64
import json
import os
import random
import urllib.request
from datetime import date, datetime, timedelta, timezone
from html import escape
from pathlib import Path

USER = "manan-dude"
FIRST_EDITION = date(2020, 12, 19)  # the day the GitHub account was opened
IST = timezone(timedelta(hours=5, minutes=30))
HERE = Path(__file__).parent
NIGHT, PANEL, TEXT, DIM, RULE = "#07080f", "#0d101d", "#eaf6ff", "#93a4bd", "#26304a"
CYAN, PINK, YELLOW = "#00e5ff", "#ff2a6d", "#fcee0a"
STORY_SECONDS = 7
W, H = 1000, 960


def github(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "the-build-times"}
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(f"https://api.github.com/{path}", headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def b64(name):
    return base64.b64encode((HERE / name).read_bytes()).decode()


def text(x, y, content, cls, size, anchor="start", fill=TEXT, extra=""):
    return f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" text-anchor="{anchor}" fill="{fill}"{extra}>{escape(str(content))}</text>'


def line(x1, y1, x2, y2, width=1, color=RULE):
    return f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{color}" stroke-width="{width}"/>'


def cut(x, y, w, h, c, attrs):
    """A panel with its top-right and bottom-left corners cut off."""
    return f'<path d="M{x} {y}H{x + w - c}L{x + w} {y + c}V{y + h}H{x + c}L{x} {y + h - c}Z" {attrs}/>'


def rain(seed):
    rng = random.Random(seed)
    drops = []
    for _ in range(46):
        x, length, seconds = rng.randint(0, W), rng.randint(30, 110), rng.uniform(2.5, 6)
        drops.append(f'<path class="r" d="M{x} -120v{length}" stroke="{rng.choice([CYAN, CYAN, PINK])}" style="animation-duration:{seconds:.1f}s;animation-delay:-{rng.uniform(0, 6):.1f}s"/>')
    return f'<g opacity=".22">{"".join(drops)}</g>'


def masthead():
    name = "THE BUILD TIMES"
    layer = lambda cls, color: f'<g class="{cls}">{text(500, 134, name, "h", 104, "middle", color)}</g>'
    return layer("g1", CYAN) + layer("g2", PINK) + text(500, 134, name, "h", 104, "middle", TEXT, ' filter="url(#glow)"')


def story(index, item):
    width = len(item["tag"]) * 9.4 + 30
    parts = [cut(40, 234, width, 30, 9, f'fill="{YELLOW}"'), text(54, 255, item["tag"], "l", 15, fill=NIGHT, extra=' letter-spacing="1"')]
    parts += [text(38, 334 + 68 * i, row, "h", 66, fill=[TEXT, CYAN][i % 2]) for i, row in enumerate(item["headline"])]
    parts += [text(40, 456 + 34 * i, row, "b", 27, fill=DIM) for i, row in enumerate(item["deck"])]
    return f'<g class="s s{index}" style="animation-delay:{index * STORY_SECONDS}s">{"".join(parts)}</g>'


def front_page(edition, user, repos, today):
    number = (today - FIRST_EDITION).days + 1
    count = len(edition["stories"])
    show = 100 / count
    p = [f'<rect width="{W}" height="{H}" fill="url(#sky)"/>', rain(number)]
    p += [text(40, 38, f"NO. {number:,}", "l", 15, fill=YELLOW), text(500, 38, "NIGHT EDITION", "l", 15, "middle", CYAN, ' letter-spacing="4"'), text(944, 38, "ONLINE", "l", 15, "end", YELLOW), f'<circle class="p" cx="954" cy="33" r="5" fill="{PINK}"/>']
    p += [masthead(), line(40, 164, 960, 164, 3, CYAN), line(40, 170, 960, 170, 1, PINK)]
    p += [text(40, 194, f"{today:%A}, {today.day} {today:%B %Y}", "b", 19), text(960, 194, "Printed every morning by GitHub Actions", "b", 19, "end"), line(40, 208, 960, 208)]
    p += [story(i, item) for i, item in enumerate(edition["stories"])]

    photo = f'<image x="680" y="234" width="280" height="310" preserveAspectRatio="xMidYMid slice" href="data:image/jpeg;base64,{b64("photo.jpg")}"/>'
    p += [f'<g clip-path="url(#frame)">{photo}<rect class="scan" x="680" y="224" width="280" height="26" fill="{CYAN}" opacity=".22"/></g>', cut(680, 234, 280, 310, 26, f'fill="none" stroke="{CYAN}" stroke-width="2"')]
    p += [text(680, 568, "Gen AI Exchange Hackathon", "l", 15, fill=DIM), line(40, 590, 960, 590)]

    p += [text(40, 626, "> LATEST DISPATCHES", "l", 17, fill=PINK, extra=' letter-spacing="1"')]
    for i, repo in enumerate(repos[:5]):
        y = 668 + i * 42
        pushed = datetime.fromisoformat(repo["pushed_at"].replace("Z", "+00:00")).astimezone(IST)
        p += [text(40, y, edition["titles"].get(repo["name"], repo["name"])[:30], "h", 24), text(410, y, repo["language"] or "", "b", 20, fill=CYAN), text(630, y, f"{pushed.day} {pushed:%b %Y}", "b", 20, "end", DIM), line(40, y + 13, 630, y + 13)]

    p += [cut(680, 612, 280, 240, 22, f'fill="{PANEL}" stroke="{PINK}" stroke-width="1.5"'), text(700, 642, "ID // PRESS", "l", 14, fill=PINK), text(700, 684, "MANAN JAIN", "h", 34), line(700, 700, 940, 700)]
    for i, (label, value) in enumerate(edition["press_card"] + [["REPOS", user["public_repos"]]]):
        y = 730 + i * 32
        p += [text(700, y, label, "l", 13, fill=DIM), text(940, y, value, "b", 20, "end", YELLOW if i == 1 else TEXT)]

    # The strip is drawn twice so it can loop without a gap.
    strip = "".join(f"<tspan>{escape(item)}</tspan><tspan>   ///   </tspan>" for item in edition["ticker"])
    span = 1900
    p += [f'<rect y="892" width="{W}" height="68" fill="{YELLOW}"/><g class="t">' + "".join(f'<text x="{40 + k * span}" y="934" class="h" font-size="22" fill="{NIGHT}" xml:space="preserve" textLength="{span}" lengthAdjust="spacing">{strip}</text>' for k in range(2)) + "</g>"]
    p += [f'<rect width="{W}" height="892" fill="url(#lines)"/>']

    fonts = "".join(f'@font-face{{font-family:{name};src:url(data:font/woff2;base64,{b64(f"fonts/{name}.woff2")}) format("woff2")}}' for name in ("headline", "body", "label"))
    css = f"""{fonts}.h{{font-family:headline,'Arial Narrow',sans-serif;font-weight:700}}.b{{font-family:body,Arial,sans-serif;font-weight:500}}.l{{font-family:label,Consolas,monospace}}
.s{{opacity:0;animation:s {count * STORY_SECONDS}s infinite}}@keyframes s{{0%{{opacity:0;transform:translateX(-14px)}}1.5%,{show - 2:.1f}%{{opacity:1;transform:none}}{show:.1f}%,100%{{opacity:0}}}}
.t{{animation:t 44s linear infinite}}@keyframes t{{to{{transform:translateX(-{span}px)}}}}
.r{{animation:r linear infinite}}@keyframes r{{to{{transform:translateY(1100px)}}}}
.scan{{animation:c 5s linear infinite}}@keyframes c{{to{{transform:translateY(330px)}}}}
.p{{animation:p 2.4s ease-in-out infinite}}@keyframes p{{50%{{opacity:.25}}}}
.g1{{transform:translate(-3px,0)}}.g2{{transform:translate(3px,0)}}.g1{{animation:a 6s steps(1) infinite}}.g2{{animation:b 6s steps(1) infinite}}
@keyframes a{{0%,100%{{transform:translate(-3px,0)}}90%{{transform:translate(-12px,3px)}}93%{{transform:translate(7px,-2px)}}96%{{transform:translate(-6px,0)}}}}
@keyframes b{{0%,100%{{transform:translate(3px,0)}}90%{{transform:translate(11px,-3px)}}93%{{transform:translate(-8px,2px)}}96%{{transform:translate(6px,0)}}}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.s0{{opacity:1}}}}"""
    title = f"The Build Times, night edition, {today.day} {today:%B %Y}. Manan Jain, AI Software Engineer at York Solutions."
    defs = f"""<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#140a26"/><stop offset=".35" stop-color="{NIGHT}"/><stop offset="1" stop-color="#071421"/></linearGradient>
<pattern id="lines" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity=".15"/></pattern>
<filter id="glow" x="-5%" y="-30%" width="110%" height="160%"><feDropShadow dx="0" dy="0" stdDeviation="7" flood-color="{CYAN}" flood-opacity=".55"/></filter>
<clipPath id="frame">{cut(680, 234, 280, 310, 26, "")}</clipPath>"""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{title}"><title>{title}</title><style>{css}</style><defs>{defs}</defs>{"".join(p)}</svg>\n'


def main():
    edition = json.loads((HERE / "edition.json").read_text(encoding="utf-8"))
    repos = [r for r in github(f"users/{USER}/repos?sort=pushed&per_page=30") if not r["fork"] and r["name"] not in edition["hide"]]
    page = front_page(edition, github(f"users/{USER}"), repos, datetime.now(IST).date())
    (HERE.parent / "assets" / "front-page.svg").write_text(page, encoding="utf-8", newline="\n")
    print(f"Printed {len(page) // 1024} KB")


if __name__ == "__main__":
    main()

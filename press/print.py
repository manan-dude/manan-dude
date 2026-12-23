"""Prints today's front page of The Build Times from live GitHub data.

Standard library only. Stories live in edition.json; run `python press/print.py` to preview.
"""
import base64
import json
import os
import urllib.request
from datetime import date, datetime, timedelta, timezone
from html import escape
from pathlib import Path

USER = "manan-dude"
FIRST_EDITION = date(2020, 12, 19)  # the day the GitHub account was opened
IST = timezone(timedelta(hours=5, minutes=30))
HERE = Path(__file__).parent
INK, PAPER, GREY, RULE = "#151515", "#f7f4ee", "#5c5852", "#cfc9bd"
STORY_SECONDS = 7


def github(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "the-build-times"}
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(f"https://api.github.com/{path}", headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def b64(name):
    return base64.b64encode((HERE / name).read_bytes()).decode()


def text(x, y, content, cls, size, anchor="start", fill=INK, extra=""):
    return f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" text-anchor="{anchor}" fill="{fill}"{extra}>{escape(str(content))}</text>'


def line(x1, y1, x2, y2, width=1, color=INK):
    return f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{color}" stroke-width="{width}"/>'


def story(index, item):
    width = len(item["tag"]) * 10.6 + 28
    parts = [f'<rect x="40" y="232" width="{width}" height="30" fill="{INK}"/>', text(54, 252, item["tag"], "l", 13, fill=PAPER, extra=' letter-spacing="2"')]
    parts += [text(38, 336 + 72 * i, row, "h", 76, extra=' letter-spacing="-1"') for i, row in enumerate(item["headline"])]
    parts += [text(40, 462 + 34 * i, row, "b", 23, fill=GREY) for i, row in enumerate(item["deck"])]
    return f'<g class="s s{index}" style="animation-delay:{index * STORY_SECONDS}s">{"".join(parts)}</g>'


def front_page(edition, user, repos, today):
    number = (today - FIRST_EDITION).days + 1
    count = len(edition["stories"])
    show = 100 / count
    p = [f'<rect width="1000" height="940" fill="{PAPER}"/>', f'<rect width="1000" height="4" fill="{INK}"/>']
    small = ' letter-spacing="1.5"'
    p += [text(40, 38, f"NO. {number:,}", "l", 13, extra=small), text(500, 38, "ENGINEERING EDITION", "l", 13, "middle", extra=small), text(960, 38, "₹ PRICELESS", "l", 13, "end", extra=small)]
    p += [text(500, 135, "THE BUILD TIMES", "h", 108, "middle"), line(40, 162, 960, 162, 3), line(40, 167, 960, 167)]
    p += [text(40, 191, f"{today:%A}, {today.day} {today:%B %Y}", "b", 16), text(960, 191, "Printed every morning by GitHub Actions", "b", 16, "end"), line(40, 206, 960, 206)]
    p += [story(i, item) for i, item in enumerate(edition["stories"])]
    p += [line(660, 232, 660, 556, 1, RULE), f'<image x="680" y="232" width="280" height="310" preserveAspectRatio="xMidYMid slice" href="data:image/jpeg;base64,{b64("photo.jpg")}"/>', f'<rect x="680" y="232" width="280" height="310" fill="url(#dots)"/>']
    p += [text(680, 562, "At the Gen AI Exchange Hackathon", "b", 15, fill=GREY), line(40, 588, 960, 588)]

    p += [text(40, 624, "LATEST DISPATCHES", "l", 14, extra=' letter-spacing="2.5"')]
    for i, repo in enumerate(repos[:5]):
        y = 664 + i * 42
        pushed = datetime.fromisoformat(repo["pushed_at"].replace("Z", "+00:00")).astimezone(IST)
        p += [text(40, y, edition["titles"].get(repo["name"], repo["name"])[:34], "h", 27), text(430, y, repo["language"] or "", "b", 17, fill=GREY), text(630, y, f"{pushed.day} {pushed:%b %Y}", "b", 17, "end", GREY), line(40, y + 13, 630, y + 13, 1, RULE)]

    p += [line(660, 612, 660, 846, 1, RULE), f'<rect x="680" y="610" width="280" height="238" fill="#fffdf8" stroke="{RULE}"/><rect x="700" y="628" width="74" height="26" fill="{INK}"/>', text(737, 646, "PRESS", "l", 12, "middle", PAPER, small), text(700, 692, "Manan Jain", "h", 34), line(700, 706, 940, 706, 1, RULE)]
    for i, (label, value) in enumerate(edition["press_card"] + [["PUBLIC REPOS", user["public_repos"]]]):
        y = 734 + i * 31
        p += [text(700, y, label, "l", 11, fill=GREY, extra=' letter-spacing="1"'), text(940, y, value, "b", 16, "end")]

    # The strip is drawn twice so it can loop without a gap.
    strip = "".join(f"<tspan>{escape(item)}</tspan><tspan fill=\"#a59f93\">   —   </tspan>" for item in edition["ticker"])
    span = 1900
    p += [f'<rect y="878" width="1000" height="62" fill="{INK}"/><g class="t">' + "".join(f'<text x="{40 + k * span}" y="916" class="b" font-size="21" fill="{PAPER}" xml:space="preserve" textLength="{span}" lengthAdjust="spacing">{strip}</text>' for k in range(2)) + "</g>"]

    fonts = "".join(f'@font-face{{font-family:{name};src:url(data:font/woff2;base64,{b64(f"fonts/{name}.woff2")}) format("woff2")}}' for name in ("headline", "body", "label"))
    css = f"""{fonts}.h{{font-family:headline,Georgia,serif;font-weight:700;font-variant-numeric:lining-nums}}.b{{font-family:body,Georgia,serif}}.l{{font-family:label,Arial,sans-serif;font-weight:500}}
.s{{opacity:0;animation:s {count * STORY_SECONDS}s infinite}}@keyframes s{{0%{{opacity:0}}2%,{show - 2:.1f}%{{opacity:1}}{show:.1f}%,100%{{opacity:0}}}}
.t{{animation:t 48s linear infinite}}@keyframes t{{to{{transform:translateX(-{span}px)}}}}
@media(prefers-reduced-motion:reduce){{.s,.t{{animation:none}}.s0{{opacity:1}}}}"""
    title = f"The Build Times, {today.day} {today:%B %Y}. Manan Jain, AI Software Engineer at York Solutions."
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 940" role="img" aria-label="{title}"><title>{title}</title><style>{css}</style><defs><pattern id="dots" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx="2" cy="2" r="1" fill="{PAPER}" opacity=".28"/></pattern></defs>{"".join(p)}</svg>\n'


def main():
    edition = json.loads((HERE / "edition.json").read_text(encoding="utf-8"))
    repos = [r for r in github(f"users/{USER}/repos?sort=pushed&per_page=30") if not r["fork"] and r["name"] not in edition["hide"]]
    page = front_page(edition, github(f"users/{USER}"), repos, datetime.now(IST).date())
    (HERE.parent / "assets" / "front-page.svg").write_text(page, encoding="utf-8", newline="\n")
    print(f"Printed {len(page) // 1024} KB")


if __name__ == "__main__":
    main()

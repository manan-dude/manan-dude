"""Draws every panel of the profile README, with a live feed from GitHub.

Standard library only. All wording lives in profile.json; run `python press/render.py` to preview.
"""
import base64
import json
import os
import random
import urllib.request
from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path

USER = "manan-dude"
IST = timezone(timedelta(hours=5, minutes=30))
HERE = Path(__file__).parent
OUT = HERE.parent / "assets"
NIGHT, PANEL, TEXT, DIM, RULE = "#07080f", "#0c1020", "#eaf6ff", "#9fb0c9", "#26304a"
CYAN, PINK, YELLOW, VIOLET = "#00e5ff", "#ff2a6d", "#fcee0a", "#a66bff"
COLORS = {"cyan": CYAN, "pink": PINK, "yellow": YELLOW, "violet": VIOLET}
MONO = 0.54  # advance width of the label font, in em


def github(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "manan-dude-profile"}
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(f"https://api.github.com/{path}", headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def b64(name):
    return base64.b64encode((HERE / name).read_bytes()).decode()


def text(x, y, content, cls, size, fill=TEXT, anchor="start", extra=""):
    return f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" text-anchor="{anchor}" fill="{fill}"{extra}>{escape(str(content))}</text>'


def cut(x, y, w, h, c, attrs):
    """A panel with its top-right and bottom-left corners cut off."""
    return f'<path d="M{x} {y}H{x + w - c}L{x + w} {y + c}V{y + h}H{x + c}L{x} {y + h - c}Z" {attrs}/>'


def panel(x, y, w, h, color, c=18):
    return cut(x, y, w, h, c, f'fill="{PANEL}" fill-opacity=".92" stroke="{color}" stroke-width="1.6"')


def heading(title, color):
    return text(24, 42, f"// {title}", "h", 27, color) + f'<path d="M{44 + len(title) * 19 + 40} 33H976" stroke="{color}" stroke-opacity=".5"/><path d="M930 33H976" stroke="{color}" stroke-width="5"/>'


def save(name, w, h, title, body, css="", defs=""):
    fonts = "".join(f'@font-face{{font-family:{f};src:url(data:font/woff2;base64,{b64(f"fonts/{f}.woff2")}) format("woff2")}}' for f in ("headline", "body", "label"))
    style = f"""{fonts}.h{{font-family:headline,'Arial Narrow',sans-serif;font-weight:700}}.b{{font-family:body,Arial,sans-serif;font-weight:500}}.l{{font-family:label,Consolas,monospace}}
.p{{animation:p 2.4s ease-in-out infinite}}@keyframes p{{50%{{opacity:.25}}}}{css}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.s0{{opacity:1!important}}}}"""
    title = escape(title, quote=True)
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{title}"><title>{title}</title><style>{style}</style>'
        f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#10071f"/><stop offset=".55" stop-color="#1b0b36"/><stop offset="1" stop-color="#3a0f45"/></linearGradient>'
        f'<filter id="glow" x="-10%" y="-40%" width="120%" height="180%"><feDropShadow dx="0" dy="0" stdDeviation="6" flood-color="{CYAN}" flood-opacity=".6"/></filter>{defs}</defs>{body}</svg>\n',
        encoding="utf-8", newline="\n")


def city(rng):
    parts = []
    for color, low, high, lit in [("#1c1140", 120, 230, "#5a3a8f"), ("#0f0b26", 70, 175, CYAN), ("#080714", 30, 105, PINK)]:
        x = -10
        while x < 1000:
            w, h = rng.randint(46, 92), rng.randint(low, high)
            top = 540 - h
            parts.append(f'<path d="M{x} 540V{top}h{w}V540z" fill="{color}"/>')
            if rng.random() > .55:
                parts.append(f'<path d="M{x + w // 2} {top}v-22" stroke="{color}" stroke-width="3"/><circle class="p" cx="{x + w // 2}" cy="{top - 24}" r="2.5" fill="{PINK}" style="animation-delay:-{rng.random() * 2:.1f}s"/>')
            for wy in range(top + 12, 530, 13):
                for wx in range(x + 8, x + w - 8, 11):
                    if rng.random() > .8:
                        parts.append(f'<path d="M{wx} {wy}h5v5h-5z" fill="{lit}" opacity="{rng.choice([.35, .6, .9])}"/>')
            x += w + rng.randint(0, 8)
    return "".join(parts)


def neon_sign(x, y, word, color, delay):
    h = len(word) * 25 + 14
    letters = "".join(text(x + 16, y + 27 + i * 25, ch, "h", 23, color, "middle") for i, ch in enumerate(word))
    return f'<g class="n" style="animation-delay:-{delay}s"><rect x="{x}" y="{y}" width="32" height="{h}" fill="{NIGHT}" stroke="{color}" stroke-width="2"/>{letters}</g>'


def hero(data):
    rng = random.Random(77)
    lines = data["roles"]
    each = 4
    show = 100 / len(lines)
    layer = lambda cls, color: f'<g class="{cls}">{text(38, 176, data["name"], "h", 106, color)}</g>'
    rain = "".join(f'<path class="r" d="M{rng.randint(0, 1000)} -120v{rng.randint(30, 100)}" stroke="{rng.choice([CYAN, CYAN, PINK])}" style="animation-duration:{rng.uniform(1.6, 4):.1f}s;animation-delay:-{rng.uniform(0, 4):.1f}s"/>' for _ in range(60))
    cars = "".join(f'<g><path d="M0 0h-{length}" stroke="{color}" stroke-width="2.5" stroke-linecap="round" opacity=".75"/><circle r="3" fill="#fff"/><animateMotion dur="{seconds}s" begin="-{begin}s" repeatCount="indefinite" path="{path}" rotate="auto"/></g>'
                   for length, color, seconds, begin, path in [(46, PINK, 9, 2, "M-60 372L1060 346"), (34, CYAN, 12, 7, "M1060 398L-60 412"), (56, YELLOW, 7, 4, "M-60 424L1060 392")])
    body = f'<g clip-path="url(#all)"><rect width="1000" height="540" fill="url(#sky)"/><circle cx="820" cy="430" r="250" fill="{PINK}" opacity=".07"/><circle cx="820" cy="430" r="160" fill="{PINK}" opacity=".08"/>{city(rng)}{cars}'
    body += neon_sign(92, 408, "RAG", CYAN, 0) + neon_sign(330, 384, "AGENT", PINK, 2) + neon_sign(560, 420, "LLM", YELLOW, 4)
    body += f'<rect width="1000" height="330" fill="{NIGHT}" opacity=".45"/><g opacity=".28">{rain}</g>'
    body += text(42, 60, "IDENTITY CONFIRMED", "l", 17, YELLOW, extra=' letter-spacing="3"') + f'<circle class="p" cx="26" cy="54" r="5" fill="{PINK}"/>'
    body += layer("g1", CYAN) + layer("g2", PINK) + text(38, 176, data["name"], "h", 106, TEXT, extra=' filter="url(#glow)"')
    body += cut(40, 200, 560, 44, 12, f'fill="{YELLOW}"') + text(56, 231, data["headline"], "h", 25, NIGHT)
    body += text(42, 292, ">", "l", 27, PINK) + "".join(f'<g class="s s{i}" style="animation-delay:{i * each}s">{text(66, 292, row, "b", 29)}</g>' for i, row in enumerate(lines))
    body += f'<g clip-path="url(#frame)"><image x="726" y="40" width="236" height="262" preserveAspectRatio="xMidYMid slice" href="data:image/jpeg;base64,{b64("photo.jpg")}"/><rect class="scan" x="726" y="20" width="236" height="22" fill="{CYAN}" opacity=".3"/></g>'
    body += cut(726, 40, 236, 262, 24, f'fill="none" stroke="{CYAN}" stroke-width="2.5"') + "</g>"
    css = f""".s{{opacity:0;animation:s {len(lines) * each}s infinite}}@keyframes s{{0%{{opacity:0;transform:translateX(-12px)}}2%,{show - 2:.1f}%{{opacity:1;transform:none}}{show:.1f}%,100%{{opacity:0}}}}
.r{{animation:r linear infinite}}@keyframes r{{to{{transform:translateY(720px)}}}}.scan{{animation:c 4s linear infinite}}@keyframes c{{to{{transform:translateY(290px)}}}}
.n{{animation:n 7s infinite}}@keyframes n{{0%,91%,95%,100%{{opacity:1}}93%,97%{{opacity:.45}}}}
.g1{{transform:translate(-3px,0);animation:a 6s steps(1) infinite}}.g2{{transform:translate(3px,0);animation:b 6s steps(1) infinite}}
@keyframes a{{0%,100%{{transform:translate(-3px,0)}}90%{{transform:translate(-13px,3px)}}93%{{transform:translate(7px,-2px)}}96%{{transform:translate(-6px,0)}}}}
@keyframes b{{0%,100%{{transform:translate(3px,0)}}90%{{transform:translate(12px,-3px)}}93%{{transform:translate(-8px,2px)}}96%{{transform:translate(6px,0)}}}}"""
    defs = f'<clipPath id="all">{cut(0, 0, 1000, 540, 34, "")}</clipPath><clipPath id="frame">{cut(726, 40, 236, 262, 24, "")}</clipPath>'
    save("hero.svg", 1000, 540, f'{data["name"].title()}, AI Software Engineer at York Solutions', body, css, defs)


def feed(data, repos, user, now):
    rows = ['<g>' + text(40, 128 + i * 33, f'{(d := datetime.fromisoformat(r["pushed_at"].replace("Z", "+00:00")).astimezone(IST)):%Y-%m-%d}', "l", 19, DIM)
            + text(180, 128 + i * 33, "PUSH", "l", 19, [CYAN, PINK, YELLOW][i % 3]) + text(248, 128 + i * 33, data["titles"].get(r["name"], r["name"])[:34], "h", 21) + text(960, 128 + i * 33, (r["language"] or "").upper(), "l", 18, DIM, "end") + "</g>" for i, r in enumerate(repos[:5])]
    body = panel(2, 2, 996, 296, CYAN, 22) + f'<rect x="3" y="3" width="972" height="40" fill="{CYAN}" opacity=".1"/>' + "".join(f'<rect x="{24 + i * 20}" y="17" width="11" height="11" fill="{c}"/>' for i, c in enumerate([PINK, YELLOW, CYAN]))
    body += text(500, 29, f"LIVE FEED  {now:%d %b %Y}".upper(), "l", 17, CYAN, "middle", ' letter-spacing="2" xml:space="preserve"') + text(40, 84, f"$ tail -f github.log   # {user['public_repos']} public repositories", "l", 20, YELLOW, extra=' xml:space="preserve"')
    body += "".join(rows) + f'<rect class="p" x="40" y="276" width="12" height="4" fill="{CYAN}"/>'
    save("feed.svg", 1000, 300, "Live feed of the latest repositories: " + ", ".join(data["titles"].get(r["name"], r["name"]) for r in repos[:5]), body)


def card(index, item):
    color = COLORS[item["color"]]
    rng = random.Random(index * 31 + 5)
    bars = "".join(f'<rect class="q" x="{338 + i * 11}" y="28" width="6" height="42" fill="{color}" opacity=".85" style="animation-duration:{rng.uniform(.9, 2.2):.2f}s;animation-delay:-{rng.random() * 2:.2f}s"/>' for i in range(11))
    body = panel(2, 2, 486, 286, color, 26) + cut(24, 26, 52, 32, 9, f'fill="{color}"') + text(50, 50, f"{index:02}", "h", 22, NIGHT, "middle") + text(90, 49, item["kind"], "l", 17, color) + bars
    body += text(24, 112, item["title"], "h", 36) + "".join(text(24, 150 + i * 29, row, "b", 24, DIM) for i, row in enumerate(item["text"]))
    x = 24
    for tag in item["tags"]:
        w = len(tag) * 16 * MONO + 18
        body += f'<rect x="{x}" y="234" width="{w:.0f}" height="28" fill="{NIGHT}" stroke="{color}" stroke-opacity=".6"/>' + text(x + 9, 253, tag, "l", 16, color)
        x = round(x + w + 7)
    if item.get("link"):
        body += text(470, 253, "OPEN >", "l", 16, TEXT, "end", ' class="p"').replace('class="l"', 'class="l p"', 1).replace(' class="p">', ">")
    save(f'card-{item["id"]}.svg', 490, 290, f'{item["title"]}: {" ".join(item["text"])}', body, ".q{transform-box:fill-box;transform-origin:bottom;animation:q 1.5s ease-in-out infinite alternate}@keyframes q{from{transform:scaleY(.15)}to{transform:scaleY(1)}}")


def career(data):
    body = panel(2, 2, 996, 486, PINK, 26) + heading("CAREER PATH", PINK)
    xs = [128 + i * 186 for i in range(len(data["career"]))]
    path = f"M0 268H{xs[0] - 60}l14 -14H{xs[1] - 70}l14 14H{xs[2] - 70}l14 14H{xs[3] - 70}l14 -14H1000"
    body += f'<path d="{path}" fill="none" stroke="{RULE}" stroke-width="7"/><path class="w" d="{path}" fill="none" stroke="{CYAN}" stroke-width="3"/>'
    for i, (x, (when, role, place)) in enumerate(zip(xs, data["career"])):
        now = i == len(xs) - 1
        color = YELLOW if now else [CYAN, PINK][i % 2]
        top = 72 if i % 2 == 0 else 326
        left = min(max(x - 112, 18), 758)
        y = 254 if i in (0,) else 268 if i in (1, 3, 4) else 282
        body += f'<path d="M{x} {y}V{top + 136 if i % 2 == 0 else top}" stroke="{color}" stroke-width="2"/>' + panel(left, top, 224, 136, color, 14)
        body += text(left + 16, top + 32, when, "l", 18, color) + "".join(text(left + 16, top + 64 + k * 26, row, "h", 21) for k, row in enumerate(role)) + text(left + 16, top + 66 + len(role) * 26, place, "b", 21, DIM)
        body += f'<path d="M{x} {y - 13}l13 13l-13 13l-13 -13z" fill="{NIGHT}" stroke="{color}" stroke-width="3"/><path class="p" d="M{x} {y - 6}l6 6l-6 6l-6 -6z" fill="{color}"/>'
    save("career.svg", 1000, 490, "Career: " + "; ".join(f'{w}, {" ".join(r)}, {p}' for w, r, p in data["career"]), body, ".w{stroke-dasharray:90 260;animation:w 5s linear infinite}@keyframes w{to{stroke-dashoffset:-1050}}")


def honours(data):
    body = panel(2, 2, 996, 326, YELLOW, 26) + heading("HACKATHON RECORD", YELLOW)
    for i, (mark, result, event, host, where, color) in enumerate(data["honours"]):
        x, c = 22 + i * 241, COLORS[color]
        cx = x + 116
        body += panel(x, 66, 232, 242, c, 16)
        body += f'<g class="z" style="animation-delay:-{i * .8}s"><path d="M{cx} 82l38 22v42l-38 22l-38 -22v-42z" fill="{NIGHT}" stroke="{c}" stroke-width="3"/><path d="M{cx} 92l29 17v32l-29 17l-29 -17v-32z" fill="{c}" opacity=".18"/>{text(cx, 138, mark, "h", 36, c, "middle")}</g>'
        body += text(cx, 204, result, "h", 23, c, "middle") + text(cx, 236, event, "b", 23, TEXT, "middle") + text(cx, 262, host, "b", 20, DIM, "middle") + text(cx, 289, where, "l", 16, DIM, "middle")
    save("honours.svg", 1000, 330, "Hackathons: " + "; ".join(f"{r.title()}, {h} {e}, {w}" for _, r, e, h, w, _ in data["honours"]), body, ".z{animation:z 3.4s ease-in-out infinite}@keyframes z{50%{transform:translateY(-5px)}}")


def stack(data):
    body = panel(2, 2, 996, 446, CYAN, 26) + heading("NEURAL STACK", CYAN)
    corners = [(22, 70), (618, 70), (22, 268), (618, 268)]
    for i, ((x, y), (name, color, tags)) in enumerate(zip(corners, data["stack"])):
        c = COLORS[color]
        side = 1 if x < 500 else -1
        edge = x + 360 if side == 1 else x
        for k in range(3):
            y0, y1 = y + 50 + k * 36, 212 + i // 2 * 60 + k * 17
            trace = f"M{edge} {y0}h{side * (16 + k * 8)}L{500 - side * 78} {y1}h{side * 24}"
            body += f'<path d="{trace}" fill="none" stroke="{RULE}" stroke-width="3"/><path class="w" d="{trace}" fill="none" stroke="{c}" stroke-width="2.5" style="animation-delay:-{(i + k) * .7:.1f}s"/>'
        body += panel(x, y, 360, 162, c, 16) + text(x + 16, y + 32, name, "h", 21, c)
        tx, ty = x + 16, y + 46
        for tag in tags:
            w = len(tag) * 17 * MONO + 18
            if tx + w > x + 350:
                tx, ty = x + 16, ty + 36
            body += f'<rect x="{tx}" y="{ty}" width="{w:.0f}" height="29" fill="{NIGHT}" stroke="{c}" stroke-opacity=".55"/>' + text(tx + 9, ty + 20, tag, "l", 17)
            tx = round(tx + w + 7)
    body += f'<rect x="446" y="198" width="108" height="108" fill="{NIGHT}" stroke="{YELLOW}" stroke-width="3"/><rect class="p" x="456" y="208" width="88" height="88" fill="{YELLOW}" opacity=".16"/>' + text(500, 248, "LLM", "h", 34, YELLOW, "middle") + text(500, 276, "CORE", "l", 20, TEXT, "middle")
    save("stack.svg", 1000, 450, "Tech stack: " + "; ".join(f'{n}: {", ".join(t)}' for n, _, t in data["stack"]), body, ".w{stroke-dasharray:22 200;animation:w 3s linear infinite}@keyframes w{to{stroke-dashoffset:-222}}")


def signoff(data):
    line, reply = data["quote"], data["call"]
    body = f'<g clip-path="url(#all)"><rect width="1000" height="190" fill="{YELLOW}"/><g class="t">' + "".join(f'<path d="M{x} 0h28l-30 30h-28zM{x} 160h28l-30 30h-28z" fill="{NIGHT}"/>' for x in range(-60, 1120, 56)) + "</g>"
    body += "".join(text(500, 76 + i * 34, row, "h", 28, NIGHT, "middle") for i, row in enumerate(line)) + text(500, 143, reply, "l", 19, NIGHT, "middle") + "</g>"
    save("signoff.svg", 1000, 190, " ".join(line) + " " + reply, body, ".t{animation:t 2.5s linear infinite}@keyframes t{to{transform:translateX(56px)}}", f'<clipPath id="all">{cut(0, 0, 1000, 190, 26, "")}</clipPath>')


def main():
    data = json.loads((HERE / "profile.json").read_text(encoding="utf-8"))
    repos = [r for r in github(f"users/{USER}/repos?sort=pushed&per_page=30") if not r["fork"] and r["name"] != USER]
    OUT.mkdir(exist_ok=True)
    hero(data)
    feed(data, repos, github(f"users/{USER}"), datetime.now(IST))
    for index, item in enumerate(data["projects"], 1):
        card(index, item)
    career(data)
    honours(data)
    stack(data)
    signoff(data)
    print("Rendered", len(list(OUT.glob("*.svg"))), "panels")


if __name__ == "__main__":
    main()

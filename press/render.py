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


def code_lines(rng, x, y, w, rows, step=11):
    """Syntax-coloured bars that type themselves out, one row after another."""
    out = []
    for i in range(rows):
        cx, end, bars = x + rng.choice([0, 10, 10, 20]), x + w, []
        for _ in range(rng.randint(2, 4)):
            length = rng.randint(12, 38)
            if cx + length > end:
                break
            bars.append(f'<path d="M{cx} {y + i * step}h{length}" stroke="{rng.choice([CYAN, PINK, YELLOW, VIOLET, TEXT, TEXT])}"/>')
            cx += length + 6
        out.append(f'<g class="k" style="animation-delay:{i * .45 - 12:.2f}s">{"".join(bars)}</g>')
    return f'<g stroke-width="4" stroke-linecap="round">{"".join(out)}</g>'


def shelf():
    """The wall shelf: books, two trophies and a neon sign above them."""
    parts, x = [], 742
    for w, h, color in [(13, 62, PINK), (17, 54, "#2b3a68"), (11, 66, CYAN), (15, 58, "#5a3a8f"), (12, 50, YELLOW), (18, 64, "#8c2350"), (12, 56, "#1f6f86")]:
        parts.append(f'<path d="M{x} {256 - h}h{w}v{h}h-{w}z" fill="{color}" opacity=".85"/><path d="M{x + 3} {268 - h}h{w - 6}M{x + 3} {244}h{w - 6}" stroke="{NIGHT}" stroke-width="2" opacity=".6"/>')
        x += w + 2
    for tx, k in [(880, 1), (924, .8)]:
        parts.append(f'<g transform="translate({tx} 256) scale({k})" fill="{YELLOW}"><path d="M-15 0h30v-9h-30z" fill="#4a3a63"/><path d="M-9 -9h18l-5 -7v-9h-8v9z"/><path d="M-15 -56h30c0 20 -5 31 -15 31s-15 -11 -15 -31z"/><path d="M-15 -51c-13 0 -10 17 3 18M15 -51c13 0 10 17 -3 18" fill="none" stroke="{YELLOW}" stroke-width="3"/><path d="M-8 -51c0 9 1 14 4 18" fill="none" stroke="#fff" stroke-width="2.5"/></g>')
    parts.append(f'<path d="M728 256h232v9h-232z" fill="#2a1d4d"/><path d="M734 268h220" stroke="{PINK}" stroke-width="3" filter="url(#soft)"/><path d="M734 268h220" stroke="#ffb3ca" stroke-width="1.5"/>')
    sign = '<path d="M800 88l-34 32l34 32M888 88l34 32l-34 32M858 78l-28 84"/>'
    return "".join(parts) + f'<g class="n" fill="none" stroke-linecap="round" stroke-linejoin="round"><g stroke="{CYAN}" stroke-width="11" filter="url(#soft)">{sign}</g><g stroke="#d8fbff" stroke-width="5">{sign}</g></g>'


def screens(rng):
    """An ultrawide with code and a knowledge graph, and an upright second monitor."""
    bezel = f'fill="#080a14" stroke="#33406a" stroke-width="2"'
    out = f'<rect x="376" y="318" width="488" height="190" rx="8" fill="{CYAN}" opacity=".35" filter="url(#soft)"/><path d="M590 500h60l10 40h-80z" fill="#12162a"/>'
    out += f'<rect x="380" y="322" width="480" height="184" rx="8" {bezel}/><rect x="388" y="330" width="464" height="168" rx="3" fill="#0b1730"/>'
    out += f'<path d="M388 330h464v13h-464z" fill="#142446"/><g><circle cx="397" cy="336.500" r="3" fill="{PINK}"/><circle cx="407" cy="336.500" r="3" fill="{YELLOW}"/><circle cx="417" cy="336.500" r="3" fill="{CYAN}"/></g>'
    out += code_lines(rng, 402, 358, 150, 13) + f'<path d="M694 343v155" stroke="#26375f" stroke-width="2"/>'
    nodes = [(770, 412, 11, YELLOW), (722, 376, 7, CYAN), (818, 372, 7, PINK), (832, 430, 6, CYAN), (724, 446, 8, VIOLET), (786, 474, 7, PINK), (768, 362, 5, TEXT)]
    out += "".join(f'<path d="M770 412L{x} {y}" stroke="{c}" stroke-width="1.8" opacity=".7"/>' for x, y, _, c in nodes[1:])
    out += "".join(f'<circle class="p" cx="{x}" cy="{y}" r="{r}" fill="{c}" style="animation-delay:-{i * .4:.1f}s"/>' for i, (x, y, r, c) in enumerate(nodes))
    out += f'<path d="M314 520h24v20h-24z" fill="#12162a"/><rect x="268" y="326" width="100" height="196" rx="7" fill="{VIOLET}" opacity=".4" filter="url(#soft)"/><rect x="270" y="328" width="98" height="192" rx="7" {bezel}/><rect x="277" y="335" width="84" height="178" rx="3" fill="#160d33"/>'
    for i, (y, w, right) in enumerate([(346, 48, 0), (374, 56, 1), (402, 60, 0), (430, 40, 1), (458, 54, 0), (486, 44, 1)]):
        x = 354 - w if right else 284
        out += f'<rect x="{x}" y="{y}" width="{w}" height="19" rx="5" fill="{PINK if right else "#2b3f78"}" opacity=".85"/><path d="M{x + 7} {y + 7}h{w - 14}M{x + 7} {y + 13}h{(w - 14) * .6:.0f}" stroke="{TEXT}" stroke-width="2" opacity=".85"/>'
    return out


def tower():
    """The PC: a glass side with three spinning fans."""
    out = f'<rect x="884" y="372" width="96" height="170" rx="7" fill="{PINK}" opacity=".35" filter="url(#soft)"/><rect x="884" y="372" width="96" height="170" rx="7" fill="#0a0c18" stroke="#46548a" stroke-width="2"/><rect x="892" y="380" width="80" height="154" rx="4" fill="#150b2c"/>'
    for cy, color in [(407, CYAN), (457, VIOLET), (507, PINK)]:
        blades = "".join(f'<path d="M932 {cy}q10 -5 9 -18q-11 1 -9 18z" transform="rotate({a} 932 {cy})"/>' for a in range(0, 360, 60))
        out += f'<circle cx="932" cy="{cy}" r="22" fill="{NIGHT}" stroke="{color}" stroke-width="4"/><g class="fan" style="transform-origin:932px {cy}px" fill="{color}" opacity=".75">{blades}</g><circle cx="932" cy="{cy}" r="4" fill="{TEXT}"/>'
    return out


def desk_things():
    """Plant, lamp, sleeping cat and coffee."""
    leaves = "".join(f'<path d="M38 500C{38 + dx * .3 - 16:.0f} {500 - h * .5:.0f} {38 + dx * .8 - 8:.0f} {500 - h * .8:.0f} {38 + dx * 1.3:.0f} {500 - h}C{38 + dx * .8 + 10:.0f} {500 - h * .6:.0f} {38 + dx * .3 + 14:.0f} {500 - h * .3:.0f} 38 500z" fill="{c}"/>' for dx, h, c in [(-26, 58, "#0f6b5c"), (26, 62, "#0f6b5c"), (-13, 84, "#16917a"), (15, 88, "#16917a"), (2, 98, "#1fb796")])
    out = f'<g class="sway">{leaves}</g><path d="M16 498h44l-6 44h-32z" fill="#7b2d5e"/><path d="M16 498h44l-1 8h-42z" fill="#a8437f"/>'
    out += f'<path d="M150 420L70 546H262Z" fill="{YELLOW}" opacity=".13"/><path d="M226 541V452L172 406" fill="none" stroke="#5b6894" stroke-width="5" stroke-linejoin="round"/><path d="M206 535h40v7h-40z" fill="#5b6894"/><path d="M182 392l-46 20l10 18l46 -20z" fill="{YELLOW}"/><circle cx="168" cy="424" r="7" fill="#fff8c2"/>'
    out += '<g><path class="tail" d="M184 536q30 4 30 -14" fill="none" stroke="#3c2b57" stroke-width="9" stroke-linecap="round"/><g class="breath"><path d="M92 543c-4 -34 24 -48 52 -46c30 2 48 20 46 46z" fill="#3c2b57"/><path d="M112 503c16 -9 42 -8 58 6" fill="none" stroke="#ffd98a" stroke-width="2.5" opacity=".8"/></g><path d="M80 522l1 -20l12 9q8 -3 16 0l12 -9l1 20q2 21 -21 21t-21 -21z" fill="#4b3870"/><path d="M89 525q4 4 8 0M105 525q4 4 8 0M98 532h6" fill="none" stroke="#ffd98a" stroke-width="2" stroke-linecap="round"/></g>'
    out += f'<g fill="none" stroke="{TEXT}" stroke-width="2.5" stroke-linecap="round" opacity=".5"><path class="steam" d="M418 530q-7 -8 0 -16t0 -16"/><path class="steam" style="animation-delay:-1.500s" d="M430 530q-7 -8 0 -16t0 -16"/></g><path d="M408 534h32v24q0 6 -6 6h-20q-6 0 -6 -6z" fill="{PINK}"/><path d="M440 540q13 0 11 9t-12 7" fill="none" stroke="{PINK}" stroke-width="4"/>'
    return out


def coder():
    """The boy, seen from behind in a gaming chair, headphones on."""
    skin, hood, hair = "#b9775a", "#27305c", "#17101f"
    keys = "".join(f'<path d="M{486 + i * 13} {552 + r * 7}h9" stroke="{[CYAN, VIOLET, PINK][(i + r) % 3]}"/>' for r in range(3) for i in range(19))
    out = f'<path d="M478 545h258l8 32h-274z" fill="#0a0d1b" stroke="#3a4673"/><g stroke-width="4">{keys}</g><rect x="752" y="546" width="78" height="32" rx="5" fill="#1b1238" stroke="{VIOLET}" stroke-opacity=".7"/><ellipse cx="786" cy="560" rx="10" ry="13" fill="#0a0d1b" stroke="{CYAN}"/>'
    out += f'<g class="type"><path d="M494 580q-2 -26 16 -27q18 1 18 25z" fill="{skin}"/></g><path d="M770 582q0 -28 16 -29q17 1 16 27z" fill="{skin}"/>'
    # Arms, then body, then the head that nods along to the music.
    for path, rim in [("M562 536L488 612L503 592", CYAN), ("M678 536L772 614L783 594", PINK)]:
        out += f'<g fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="{path}" stroke="{rim}" stroke-width="43"/><path d="{path}" stroke="#222b57" stroke-width="37"/></g>'
    out += f'<path d="M526 690Q520 540 552 510Q580 494 620 494T688 510Q720 540 714 690Z" fill="{hood}"/><path d="M526 640Q522 540 552 510Q572 498 596 495" fill="none" stroke="{CYAN}" stroke-width="3"/><path d="M714 640Q718 540 688 510Q668 498 644 495" fill="none" stroke="{PINK}" stroke-width="3"/>'
    out += f'<g class="nod"><path d="M602 462h36v44h-36z" fill="#945a45"/><path d="M578 420q-10 2 -7 16t12 14zM662 420q10 2 7 16t-12 14z" fill="{skin}"/>'
    out += f'<path d="M577 432Q566 398 582 380Q580 368 594 371Q602 357 616 364Q628 352 640 365Q656 361 657 376Q673 388 664 412Q668 440 655 462Q650 480 641 474Q636 486 628 477Q620 487 612 477Q603 486 599 474Q589 479 585 461Q576 448 577 432Z" fill="{hair}"/>'
    out += f'<path d="M598 381q-9 10 -9 26M616 373q-8 14 -6 32M638 375q10 12 9 30M606 440q4 14 12 20M640 436q-2 14 -9 22" fill="none" stroke="#4a3560" stroke-width="3" stroke-linecap="round"/><path d="M574 420Q568 392 582 380Q580 368 594 371" fill="none" stroke="{CYAN}" stroke-width="2.5" opacity=".9"/><path d="M666 420Q672 390 657 376Q656 364 642 365" fill="none" stroke="{PINK}" stroke-width="2.5" opacity=".9"/>'
    out += f'<path d="M570 424Q566 351 620 350T670 424" fill="none" stroke="#dfe8ff" stroke-width="8"/><rect x="558" y="408" width="19" height="46" rx="9" fill="#dfe8ff"/><rect x="663" y="408" width="19" height="46" rx="9" fill="#dfe8ff"/><path class="p" d="M562 418v26" stroke="{CYAN}" stroke-width="4" stroke-linecap="round"/><path class="p" d="M678 418v26" stroke="{PINK}" stroke-width="4" stroke-linecap="round"/></g>'
    out += f'<path d="M574 506Q620 474 666 506Q672 532 620 536T574 506Z" fill="#323d74"/><path d="M584 508Q620 488 656 508" fill="none" stroke="#1a2146" stroke-width="4"/>'
    # The chair: arm rests, seat, winged back, headrest cut-outs.
    out += f'<path d="M614 690h12v40h-12z" fill="#2a3150"/><path d="M508 640h-22q-8 0 -8 8t8 8h14v40h24zM732 640h22q8 0 8 8t-8 8h-14v40h-24z" fill="#151a2e" stroke="#3a4673" stroke-width="2"/><path d="M506 688h228l10 14q-124 20 -248 0z" fill="#0b0d19" stroke="#3a4673" stroke-width="2"/>'
    out += f'<path d="M572 538Q620 526 668 538L684 556Q722 562 726 592L712 676Q708 696 684 696H556Q532 696 528 676L514 592Q518 562 556 556Z" fill="#10131f" stroke="{PINK}" stroke-width="3"/><path d="M574 556Q620 546 666 556L656 682H584Z" fill="#1d2238"/><path d="M530 596L544 676H568L558 578Q534 578 530 596ZM710 596L696 676H672L682 578Q706 578 710 596Z" fill="{PINK}" opacity=".55"/><path d="M588 562h22l-4 10h-16zM652 562h-22l4 10h16z" fill="#07080f"/><path d="M590 648h60" stroke="{PINK}" stroke-width="4"/>'
    return out + text(620, 622, "MJ", "h", 28, CYAN, "middle")


def room(rng):
    """The whole scene: wall, panoramic window, desk and everything on it."""
    cars = "".join(f'<g><path d="M0 0h-{length}" stroke="{color}" stroke-width="2.5" stroke-linecap="round" opacity=".75"/><circle r="3" fill="#fff"/><animateMotion dur="{seconds}s" begin="-{begin}s" repeatCount="indefinite" path="{path}" rotate="auto"/></g>'
                   for length, color, seconds, begin, path in [(46, PINK, 9, 2, "M-60 372L1060 346"), (34, CYAN, 12, 7, "M1060 398L-60 412"), (56, YELLOW, 7, 4, "M-60 344L1060 372")])
    rain = "".join(f'<path class="r" d="M{rng.randint(0, 1000)} 180v{rng.randint(20, 60)}" stroke="{rng.choice([CYAN, CYAN, PINK])}" style="animation-duration:{rng.uniform(1.2, 3):.1f}s;animation-delay:-{rng.uniform(0, 3):.1f}s"/>' for _ in range(50))
    out = f'<rect width="1000" height="720" fill="#0d0a1f"/><g clip-path="url(#window)"><rect y="312" width="1000" height="230" fill="url(#sky)"/>{city(rng)}{cars}<g opacity=".5">{rain}</g></g>'
    out += neon_sign(218, 392, "RAG", CYAN, 0)
    out += f'<path d="M0 308h1000v8h-1000zM250 312h6v230h-6zM872 312h6v230h-6z" fill="#241a45"/><path d="M0 306h1000" stroke="{VIOLET}" stroke-width="7" filter="url(#soft)"/><path d="M0 306h1000" stroke="#d9c4ff" stroke-width="2"/>'
    out += shelf()
    out += f'<rect y="590" width="1000" height="130" fill="#0a0818"/><ellipse cx="500" cy="716" rx="290" ry="46" fill="{VIOLET}" opacity=".2"/>'
    for x in (40, 800):
        out += f'<path d="M{x} 590h160v130h-160z" fill="#171232"/>' + "".join(f'<path d="M{x + 8} {y}h144v52h-144z" fill="#211a45"/><path d="M{x + 62} {y + 12}h36" stroke="{CYAN}" stroke-width="3" opacity=".7"/>' for y in (602, 662))
    out += f'<path d="M0 536h1000v44h-1000z" fill="#2c2050"/><ellipse cx="620" cy="548" rx="330" ry="26" fill="{CYAN}" opacity=".16"/><path d="M0 580h1000v13h-1000z" fill="#1a1236"/><path d="M0 595h1000" stroke="{PINK}" stroke-width="7" filter="url(#soft)"/><path d="M0 594h1000" stroke="#ffc2d5" stroke-width="2"/>'
    return out + screens(rng) + tower() + desk_things() + coder()


def hero(data):
    rng = random.Random(77)
    lines = data["roles"]
    each = 4
    show = 100 / len(lines)
    layer = lambda cls, color: f'<g class="{cls}">{text(38, 176, data["name"], "h", 106, color)}</g>'
    body = f'<g clip-path="url(#all)">{room(rng)}'
    body += text(42, 60, "IDENTITY CONFIRMED", "l", 17, YELLOW, extra=' letter-spacing="3"') + f'<circle class="p" cx="26" cy="54" r="5" fill="{PINK}"/>'
    body += layer("g1", CYAN) + layer("g2", PINK) + text(38, 176, data["name"], "h", 106, TEXT, extra=' filter="url(#glow)"')
    body += cut(40, 200, 560, 44, 12, f'fill="{YELLOW}"') + text(56, 231, data["headline"], "h", 25, NIGHT)
    body += text(42, 292, ">", "l", 27, PINK) + "".join(f'<g class="s s{i}" style="animation-delay:{i * each}s">{text(66, 292, row, "b", 29)}</g>' for i, row in enumerate(lines))
    body += "</g>"
    css = f""".s{{opacity:0;animation:s {len(lines) * each}s infinite}}@keyframes s{{0%{{opacity:0;transform:translateX(-12px)}}2%,{show - 2:.1f}%{{opacity:1;transform:none}}{show:.1f}%,100%{{opacity:0}}}}
.r{{animation:r linear infinite}}@keyframes r{{to{{transform:translateY(420px)}}}}
.k{{animation:k 12s infinite}}@keyframes k{{0%{{opacity:0}}3%,92%{{opacity:1}}97%,100%{{opacity:0}}}}
.fan{{animation:f 2.5s linear infinite}}@keyframes f{{to{{transform:rotate(360deg)}}}}
.nod{{transform-origin:620px 500px;animation:nod 1.8s ease-in-out infinite}}@keyframes nod{{0%,100%{{transform:rotate(-1.5deg)}}50%{{transform:rotate(1.5deg) translateY(2px)}}}}
.type{{animation:t .5s ease-in-out infinite}}@keyframes t{{50%{{transform:translate(3px,-3px)}}}}
.breath{{transform-origin:140px 543px;animation:br 4s ease-in-out infinite}}@keyframes br{{50%{{transform:scaleY(1.05)}}}}
.tail{{transform-origin:184px 536px;animation:tl 3s ease-in-out infinite}}@keyframes tl{{50%{{transform:rotate(-14deg)}}}}
.sway{{transform-origin:38px 500px;animation:sw 6s ease-in-out infinite}}@keyframes sw{{50%{{transform:rotate(2.5deg)}}}}
.steam{{animation:st 3s ease-in-out infinite}}@keyframes st{{0%{{opacity:0;transform:translateY(5px)}}50%{{opacity:1}}100%{{opacity:0;transform:translateY(-8px)}}}}
.n{{animation:n 7s infinite}}@keyframes n{{0%,91%,95%,100%{{opacity:1}}93%,97%{{opacity:.45}}}}
.g1{{transform:translate(-3px,0);animation:a 6s steps(1) infinite}}.g2{{transform:translate(3px,0);animation:b 6s steps(1) infinite}}
@keyframes a{{0%,100%{{transform:translate(-3px,0)}}90%{{transform:translate(-13px,3px)}}93%{{transform:translate(7px,-2px)}}96%{{transform:translate(-6px,0)}}}}
@keyframes b{{0%,100%{{transform:translate(3px,0)}}90%{{transform:translate(12px,-3px)}}93%{{transform:translate(-8px,2px)}}96%{{transform:translate(6px,0)}}}}"""
    defs = f'<clipPath id="all">{cut(0, 0, 1000, 720, 34, "")}</clipPath><clipPath id="window"><path d="M0 312h1000v230h-1000z"/></clipPath><filter id="soft" x="0" y="0" width="1000" height="720" filterUnits="userSpaceOnUse"><feGaussianBlur stdDeviation="8"/></filter>'
    save("hero.svg", 1000, 720, f'{data["name"].title()}, {data["headline"].title()}. A boy codes at a glowing desk while rain falls on a neon city.', body, css, defs)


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

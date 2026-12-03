#!/usr/bin/env python3
"""Generate all bazaar illustrations and step diagrams as SVG.

Run:  python3 bazaar/images/src/make_images.py
Output: bazaar/images/*.svg  (PNG copies: see render_png.js)
"""
from math import cos, sin, pi, radians
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent

# ---------- palette ----------
BG = "#F7F3EC"; RED = "#B3202A"; RED2 = "#C42A33"; DRED = "#8E1820"
GREEN = "#2F5233"; WOOD = "#C8A27A"; DWOOD = "#A9844E"; INK = "#2B2B2B"
CREAM = "#F3EBDD"; JUTE = "#C9A66B"; CARD = "#D2B48C"; GREY = "#8A8A8A"
AMBER = "#C98A1B"; LINE = "#E5DED2"
SERIF = "Georgia, 'Times New Roman', serif"
SANS = "'Helvetica Neue', Helvetica, Arial, sans-serif"

DEFS = f"""<defs>
<pattern id="ribH" width="10" height="7" patternUnits="userSpaceOnUse"><rect width="10" height="7" fill="{RED}"/><path d="M0,6.2H10" stroke="{DRED}" stroke-width="1.7"/></pattern>
<pattern id="ribV" width="7" height="10" patternUnits="userSpaceOnUse"><rect width="7" height="10" fill="{RED2}"/><path d="M6.1,0V10" stroke="{DRED}" stroke-width="1.7"/></pattern>
<pattern id="juteP" width="12" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(-7)"><rect width="12" height="5" fill="{JUTE}"/><path d="M0,4.2H12" stroke="#9C7A45" stroke-width="1.3"/></pattern>
<pattern id="feltP" width="6" height="6" patternUnits="userSpaceOnUse"><rect width="6" height="6" fill="{DRED}"/><circle cx="2" cy="2" r="0.6" fill="#7A1219"/></pattern>
<radialGradient id="woodG" cx="0.35" cy="0.32" r="0.8"><stop offset="0" stop-color="#F0DDBE"/><stop offset="1" stop-color="#B98F5F"/></radialGradient>
<linearGradient id="shade" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0.20"/><stop offset="0.45" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.25"/></linearGradient>
<marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="{INK}"/></marker>
<marker id="arrR" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="{RED}"/></marker>
<filter id="sh" x="-10%" y="-10%" width="120%" height="125%"><feDropShadow dx="0" dy="2" stdDeviation="3" flood-opacity="0.12"/></filter>
</defs>"""


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'font-family="{SANS}"><title>{title}</title>{DEFS}'
            f'<rect width="{w}" height="{h}" fill="{BG}"/>{body}</svg>')


def save(name, content):
    (OUT / name).write_text(content, encoding="utf-8")
    print("wrote", name)


def T(x, y, s, size=14, color=INK, anchor="start", weight="normal", family=SANS, style=""):
    s = s.replace("&", "&amp;").replace("<", "&lt;")
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" text-anchor="{anchor}" '
            f'font-weight="{weight}" font-family="{family}" {style}>{s}</text>')


def TL(x, y, lines, size=13, lh=None, **kw):
    lh = lh or size * 1.3
    return "".join(T(x, y + i * lh, l, size, **kw) for i, l in enumerate(lines))


def C(cx, cy, r, fill, extra=""):
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" {extra}/>'


def L(x1, y1, x2, y2, color=INK, w=1.5, extra=""):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{w}" {extra}/>'


def arrow(x1, y1, x2, y2, color=INK, w=2, curve=0):
    mk = "arrR" if color == RED else "arr"
    if curve:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        dx, dy = x2 - x1, y2 - y1
        cx, cy = mx - dy * curve, my + dx * curve
        return (f'<path d="M{x1:.1f},{y1:.1f} Q{cx:.1f},{cy:.1f} {x2:.1f},{y2:.1f}" fill="none" stroke="{color}" '
                f'stroke-width="{w}" marker-end="url(#{mk})"/>')
    return L(x1, y1, x2, y2, color, w, f'marker-end="url(#{mk})"')


def g(x, y, s, inner):
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({s})">{inner}</g>'


# ---------- building blocks ----------
def pompom(cx, cy, r, col=RED, dcol=DRED):
    out = [C(cx, cy, r * 0.9, col)]
    for i in range(16):
        a = 2 * pi * i / 16
        out.append(C(cx + cos(a) * r * 0.72, cy + sin(a) * r * 0.72, r * 0.3, col))
    for i in range(22):
        a = 2 * pi * i / 22 + 0.13
        out.append(L(cx + cos(a) * r * 0.25, cy + sin(a) * r * 0.25, cx + cos(a) * r * 0.97,
                     cy + sin(a) * r * 0.97, dcol, max(r * 0.05, 0.6), 'stroke-opacity="0.55" stroke-linecap="round"'))
    out.append(C(cx - r * 0.3, cy - r * 0.3, r * 0.28, "#fff", 'fill-opacity="0.13"'))
    return "".join(out)


def bead(cx, cy, r):
    return (C(cx, cy, r, "url(#woodG)", f'stroke="{DWOOD}" stroke-width="{max(r*0.07,0.6):.2f}"') +
            C(cx - r * 0.35, cy - r * 0.35, r * 0.22, "#fff", 'fill-opacity="0.45"'))


def star(cx, cy, R, fill, stroke="none", n=5, ratio=0.45, sw=1.5):
    pts = []
    for i in range(2 * n):
        rr = R if i % 2 == 0 else R * ratio
        a = -pi / 2 + i * pi / n
        pts.append(f"{cx + cos(a) * rr:.1f},{cy + sin(a) * rr:.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'


def donut(cx, cy, R, r, fill=CARD, stroke="#A68A64"):
    return (f'<path d="M{cx-R},{cy} a{R},{R} 0 1,0 {2*R},0 a{R},{R} 0 1,0 {-2*R},0 Z '
            f'M{cx-r},{cy} a{r},{r} 0 1,0 {2*r},0 a{r},{r} 0 1,0 {-2*r},0 Z" fill="{fill}" fill-rule="evenodd" '
            f'stroke="{stroke}" stroke-width="1.5"/>')


def wrapped_donut(cx, cy, R, r, n=90):
    out = [donut(cx, cy, R, r)]
    for i in range(n):
        a = 2 * pi * i / n
        out.append(L(cx + cos(a) * (r - 1), cy + sin(a) * (r - 1), cx + cos(a) * (R + 2), cy + sin(a) * (R + 2),
                     RED if i % 3 else DRED, 2.6, 'stroke-linecap="round"'))
    return "".join(out)


def scissors(x, y, s=1, rot=0):
    inner = (f'<g transform="rotate({rot})">'
             f'<circle cx="-9" cy="12" r="6" fill="none" stroke="{INK}" stroke-width="2.5"/>'
             f'<circle cx="9" cy="12" r="6" fill="none" stroke="{INK}" stroke-width="2.5"/>'
             f'<path d="M-5,7 L6,-22 M5,7 L-6,-22" stroke="#9AA3AD" stroke-width="3.5" stroke-linecap="round"/>'
             f'<circle cx="0" cy="-1" r="1.8" fill="{INK}"/></g>')
    return g(x, y, s, inner)


def yarn_ball(cx, cy, r, col=RED):
    out = [C(cx, cy, r, col)]
    for k in range(5):
        a = k * 0.6
        out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{r*0.95:.1f}" ry="{r*0.35:.1f}" fill="none" stroke="{DRED}" '
                   f'stroke-width="1.4" transform="rotate({a*57:.0f} {cx} {cy})"/>')
    return "".join(out)


def glue_dot(x, y, r=5):
    return C(x, y, r, "#FFF3C4", 'stroke="#D9A520" stroke-width="1.5"')


def penguin_pin(cx, cy, r):
    k = r / 15
    return (C(cx, cy, r, "#fff", f'stroke="#BDBDBD" stroke-width="{1.4*k:.2f}"') +
            f'<ellipse cx="{cx}" cy="{cy+1*k}" rx="{5*k}" ry="{6.5*k}" fill="{INK}"/>' +
            f'<ellipse cx="{cx}" cy="{cy+2*k}" rx="{3*k}" ry="{4.6*k}" fill="#fff"/>' +
            C(cx, cy - 6 * k, 3.8 * k, INK) +
            f'<path d="M{cx-1.3*k},{cy-5.6*k} L{cx+1.3*k},{cy-5.6*k} L{cx},{cy-3.6*k}Z" fill="#F29D1F"/>' +
            f'<rect x="{cx-4.2*k}" y="{cy-3.2*k}" width="{8.4*k}" height="{2*k}" rx="{0.8*k}" fill="{RED}"/>' +
            f'<rect x="{cx+2*k}" y="{cy-2.2*k}" width="{1.8*k}" height="{4*k}" fill="{RED}"/>' +
            f'<rect x="{cx-10*k}" y="{cy+5.6*k}" width="{20*k}" height="{6*k}" rx="{1*k}" fill="{RED}"/>' +
            T(cx, cy + 10.4 * k, "JOY", 5.2 * k, "#fff", "middle", "bold"))


# ---------- the five products (local coordinates) ----------
def gnome(base=True, loop=True, pin=True):
    """Local box ~ (0..200, 0..445). Base sits at bottom."""
    o = []
    if loop:
        o.append(f'<path d="M100,46 C74,0 126,0 100,46" fill="none" stroke="{DWOOD}" stroke-width="3.2"/>')
    if base:
        o.append(f'<rect x="44" y="378" width="112" height="64" rx="22" fill="url(#feltP)"/>')
        o.append(f'<rect x="44" y="378" width="112" height="64" rx="22" fill="url(#shade)"/>')
    o.append('<polygon points="100,72 50,272 150,272" fill="url(#ribH)"/>')
    o.append('<polygon points="100,72 50,272 150,272" fill="url(#shade)"/>')
    o.append(f'<path d="M48,288 C40,350 66,412 100,442 C134,412 160,350 152,288 Z" fill="{CREAM}"/>')
    for dx in (-38, -24, -10, 6, 20, 34):
        o.append(f'<path d="M{100+dx},296 C{100+dx*1.08},352 {100+dx*0.62},402 {100+dx*0.22},434" fill="none" '
                 f'stroke="#D8C8AC" stroke-width="1.6"/>')
    o.append('<rect x="40" y="254" width="120" height="40" rx="15" fill="url(#ribV)"/>')
    o.append('<rect x="40" y="254" width="120" height="40" rx="15" fill="url(#shade)"/>')
    o.append(pompom(100, 64, 27))
    o.append(bead(100, 308, 19))
    if pin:
        o.append(penguin_pin(135, 274, 15))
    return "".join(o)


def pinecone_gnome(loop=True):
    """Local box ~ (0..120, -4..178)."""
    o = []
    if loop:
        o.append(f'<path d="M60,20 C44,-8 76,-8 60,20" fill="none" stroke="{DWOOD}" stroke-width="2.4"/>')
    o.append(f'<ellipse cx="60" cy="138" rx="35" ry="40" fill="#6B4423"/>')
    for row in range(7):
        yy = 106 + row * 10
        span = 35 * max(0.0, 1 - ((yy - 138) / 42) ** 2) ** 0.5
        off = 0 if row % 2 else 7
        x = 60 - span + 6 + off
        while x < 60 + span - 4:
            o.append(f'<path d="M{x-7:.1f},{yy} Q{x:.1f},{yy+12} {x+7:.1f},{yy} Z" fill="#8B5A2B" stroke="#4E3219" stroke-width="1"/>')
            x += 14
    o.append(f'<path d="M30,98 C28,130 44,158 60,172 C76,158 92,130 90,98 Z" fill="{CREAM}"/>')
    for dx in (-18, -8, 2, 12):
        o.append(f'<path d="M{60+dx},104 C{60+dx},130 {60+dx*0.6},150 {60+dx*0.3},166" fill="none" stroke="#D8C8AC" stroke-width="1.2"/>')
    o.append(f'<polygon points="60,18 25,100 95,100" fill="{RED2}"/>')
    o.append('<polygon points="60,18 25,100 95,100" fill="url(#shade)"/>')
    o.append(f'<path d="M25,100 Q60,107 95,100" fill="none" stroke="{DRED}" stroke-width="3"/>')
    o.append(pompom(60, 18, 8))
    o.append(bead(60, 107, 9))
    return "".join(o)


def jute_tree():
    """Local box ~ (0..140, 0..232)."""
    o = [f'<polygon points="70,32 18,218 122,218" fill="url(#juteP)"/>',
         '<polygon points="70,32 18,218 122,218" fill="url(#shade)"/>',
         f'<ellipse cx="70" cy="222" rx="58" ry="9" fill="{GREEN}"/>']
    for (x, y) in [(64, 80), (86, 128), (46, 165), (95, 192), (60, 205)]:
        o.append(pompom(x, y, 7.5))
    for (x, y) in [(78, 100), (55, 132), (80, 166)]:
        o.append(bead(x, y, 6))
    o.append(star(70, 22, 17, "url(#woodG)", DWOOD))
    return "".join(o)


def stocking(candy=True, loop=True):
    """Local box ~ (0..150, -16..188)."""
    o = []
    if loop:
        o.append(f'<path d="M36,36 C18,8 46,0 46,32" fill="none" stroke="{DWOOD}" stroke-width="2.6"/>')
    if candy:
        o.append('<path d="M80,46 L80,6 C80,-12 102,-12 102,6" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round"/>')
        o.append(f'<path d="M80,46 L80,6 C80,-12 102,-12 102,6" fill="none" stroke="{RED}" stroke-width="8" stroke-dasharray="5 6"/>')
    body = "M30,46 L94,46 L94,118 C94,140 106,146 122,146 C148,146 150,188 120,188 L64,188 C40,188 30,170 30,148 Z"
    o.append(f'<path d="{body}" fill="{RED}" stroke="{DRED}" stroke-width="2"/>')
    o.append(f'<path d="{body}" fill="url(#shade)"/>')
    lace = "M31,58 L31,148 C31,169 41,186 64,186 L120,186 C147,186 146,147 122,147 C105,147 93,140 93,118 L93,58"
    o.append(f'<path d="{lace}" fill="none" stroke="{CREAM}" stroke-width="3" stroke-dasharray="3 6"/>')
    o.append(f'<rect x="24" y="32" width="78" height="28" rx="6" fill="#FBF8F3" stroke="#D9D2C5" stroke-width="1.5"/>')
    o.append(bead(88, 46, 7))
    return "".join(o)


def garland(x0, y0, w, sag, label=True):
    """Garland hanging between (x0,y0) and (x0+w,y0)."""
    p0, p1, p2 = (x0, y0), (x0 + w / 2, y0 + 2 * sag), (x0 + w, y0)

    def pt(t):
        return ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
    o = [f'<path d="M{p0[0]},{p0[1]} Q{p1[0]},{p1[1]} {p2[0]},{p2[1]}" fill="none" stroke="{DWOOD}" stroke-width="2.4"/>']
    items = (["B", "B", "B", "P"] * 4)[:-1] + ["P"]
    items = ["B", "B", "B", "P"] * 3 + ["B", "B", "B"]
    n = len(items)
    for i, it in enumerate(items):
        t = 0.13 + 0.74 * i / (n - 1)
        x, y = pt(t)
        o.append(bead(x, y, 8) if it == "B" else pompom(x, y + 2, 12))
    for t in (0.0, 1.0):
        x, y = pt(t)
        o.append(L(x, y, x, y + 26, DWOOD, 2))
        o.append(star(x, y + 40, 15, GREEN, "#203A24"))
    return "".join(o)


# =====================================================================
# 1. Product lineup
# =====================================================================
def lineup():
    W, H = 1400, 640
    b = [T(W / 2, 58, "The Bazaar Lineup", 34, INK, "middle", "bold", SERIF),
         T(W / 2, 88, "5 products · one shared material kit (red yarn, wooden beads, merino, felt, jute)", 16, GREY, "middle")]
    ground = 470
    b.append(L(40, ground + 4, W - 40, ground + 4, LINE, 2))
    for cx, wdt in [(170, 120), (430, 70), (665, 80), (1225, 80)]:
        b.append(f'<ellipse cx="{cx}" cy="{ground+4}" rx="{wdt}" ry="9" fill="#000" fill-opacity="0.07"/>')
    s = 0.8
    b.append(g(170 - 100 * s, ground - 442 * s, s, gnome()))
    # pine-cone gnomes hanging from a twig
    b.append(f'<path d="M345,190 Q430,176 515,192" stroke="#6B4423" stroke-width="6" fill="none" stroke-linecap="round"/>')
    for cx, sc, dy in [(385, 0.78, 0), (470, 0.95, 10)]:
        b.append(L(cx, 184, cx, 214 + dy, DWOOD, 2))
        b.append(g(cx - 60 * sc, 212 + dy, sc, pinecone_gnome()))
    s = 1.25
    b.append(g(665 - 70 * s, ground - 232 * s, s, jute_tree()))
    # garland between two nails
    b.append(C(800, 210, 5, "#777") + C(1050, 210, 5, "#777"))
    b.append(garland(800, 210, 250, 70))
    s = 1.35
    b.append(g(1225 - 88 * s, ground - 188 * s, s, stocking()))
    labels = [(170, "1 · Scandinavian Gnome", "€12 shelf / €10 hanging", "cost €2.78"),
              (430, "2 · Pine-Cone Gnome", "€4 · 3 for €10", "cost €0.73"),
              (665, "3 · Jute Mini Tree", "€6", "cost €1.58"),
              (925, "4 · Bead & Pom-Pom Garland", "€6 · 1.2 m", "cost €1.50"),
              (1225, "5 · Felt Mini Stocking", "€4 · with candy cane", "cost €0.71")]
    for cx, name, price, cost in labels:
        b.append(T(cx, 520, name, 17, INK, "middle", "bold"))
        b.append(f'<rect x="{cx-88}" y="534" width="176" height="30" rx="15" fill="{RED}"/>')
        b.append(T(cx, 554, price, 14, "#fff", "middle", "bold"))
        b.append(T(cx, 588, cost, 13, GREY, "middle"))
    b.append(T(W / 2, 625, "Illustrations, not to scale. Photograph your own prototypes for the booth sign and the deck.", 12, GREY, "middle", style='font-style="italic"'))
    save("lineup.svg", svg(W, H, "".join(b), "Bazaar product lineup"))


# =====================================================================
# 2. Gnome anatomy
# =====================================================================
def gnome_anatomy():
    W, H = 1320, 720
    s = 1.3
    x0, y0 = 520 - 100 * s, 90
    P = lambda lx, ly: (x0 + lx * s, y0 + ly * s)
    b = [T(40, 52, "Product 1 · The Scandinavian Gnome: anatomy", 28, INK, "start", "bold", SERIF),
         T(40, 78, "Every part, its material and its size. Two display versions on the right.", 15, GREY)]
    b.append(f'<ellipse cx="520" cy="{y0+442*s+4}" rx="130" ry="10" fill="#000" fill-opacity="0.07"/>')
    b.append(g(x0, y0, s, gnome()))
    callouts = [
        ((100, 18), "left", 120, ["Hanging loop", "25 cm jute twine 2 mm"]),
        ((84, 52), "left", 190, ["Pom-pom Ø 4 cm", "red yarn on 2 card donuts (Ø50/20 mm)"]),
        ((80, 170), "left", 300, ["Hat 12–13 cm", "red chunky yarn wound in rows", "on a 150 mm foam cone"]),
        ((48, 276), "left", 430, ["Folded 'ribbed' cuff", "yarn wrapped on a 2 cm", "toilet-roll ring (no knitting)"]),
        ((60, 410), "left", 590, ["Weighted base (shelf version)", "felt tube + 80 g rice"]),
        ((140, 266), "right", 400, ["'JOY' penguin pin Ø 30 mm", "felt disc + brooch pin (DIY)", "or a ready-made pin"]),
        ((112, 300), "right", 480, ["Nose: Ø 20 mm natural", "beech bead, under the cuff"]),
        ((130, 360), "right", 565, ["Beard 10–12 cm", "5 g cream merino roving", "(or brushed macramé cord)"]),
    ]
    for (lx, ly), side, ty, lines in callouts:
        px, py = P(lx, ly)
        tx = 300 if side == "left" else 730
        b.append(C(px, py, 4.5, INK))
        b.append(f'<polyline points="{px:.1f},{py:.1f} {tx + (12 if side=="left" else -12):.1f},{ty:.1f} {tx + (2 if side=="left" else -2)},{ty}" '
                 f'fill="none" stroke="{INK}" stroke-width="1.3"/>')
        anchor = "end" if side == "left" else "start"
        b.append(T(tx - 6 if side == "left" else tx + 6, ty + 5, lines[0], 15, INK, anchor, "bold"))
        b.append(TL(tx - 6 if side == "left" else tx + 6, ty + 24, lines[1:], 13, anchor=anchor, color="#555"))
    # height dimension
    top, bot = P(0, 38)[1], P(0, 442)[1]
    b.append(L(690, top, 690, bot, GREY, 1.2, 'marker-start="url(#arr)" marker-end="url(#arr)"'))
    b.append(T(0, 0, "≈ 23 cm tall", 15, GREY, "middle", "bold").replace("<text ", f'<text transform="translate(708,{(top+bot)/2 - 120:.0f}) rotate(90)" '))
    # display options panel
    px0 = 960
    b.append(f'<rect x="{px0}" y="110" width="330" height="580" rx="18" fill="#fff" stroke="{LINE}" filter="url(#sh)"/>')
    b.append(T(px0 + 165, 148, "Two display versions", 18, INK, "middle", "bold", SERIF))
    b.append(f'<path d="M{px0+20},200 Q{px0+90},188 {px0+150},204" stroke="{GREEN}" stroke-width="7" fill="none" stroke-linecap="round"/>')
    for k in range(5):
        xx = px0 + 30 + k * 26
        b.append(L(xx, 197, xx + 10, 214, GREEN, 3))
        b.append(L(xx, 197, xx - 6, 216, GREEN, 3))
    ss = 0.55
    b.append(g(px0 + 85 - 100 * ss, 200, ss, gnome(base=False)))
    b.append(g(px0 + 245 - 100 * ss, 640 - 442 * ss, ss, gnome(base=True, loop=False)))
    b.append(L(px0 + 180, 642, px0 + 315, 642, "#BBB", 3))
    b.append(T(px0 + 85, 470, "A · Hanging", 16, INK, "middle", "bold"))
    b.append(TL(px0 + 85, 492, ["jute loop, no base", "for the Christmas tree", "€10"], 13, anchor="middle", color="#555"))
    b.append(T(px0 + 245, 330, "B · Shelf", 16, INK, "middle", "bold"))
    b.append(TL(px0 + 245, 352, ["felt + rice base,", "stands on a desk", "€12"], 13, anchor="middle", color="#555"))
    save("p1-gnome-anatomy.svg", svg(W, H, "".join(b), "Scandinavian gnome anatomy"))


# =====================================================================
# Step-panel framework
# =====================================================================
PW, PH, GAP, M = 290, 310, 20, 30
WHO = {"KIDS": GREEN, "ADULT": RED, "KIDS + ADULT": AMBER}


def panel(i, title_lines, who, content, note=None):
    o = [f'<rect width="{PW}" height="{PH}" rx="16" fill="#fff" stroke="{LINE}" filter="url(#sh)"/>',
         C(26, 28, 16, RED), T(26, 34, str(i), 16, "#fff", "middle", "bold")]
    o.append(TL(50, 25, title_lines, 14, 18, weight="bold"))
    col = WHO[who]
    wdt = 12 + len(who) * 7.5
    o.append(f'<rect x="{PW-wdt-10}" y="{PH-34}" width="{wdt}" height="22" rx="11" fill="{col}"/>')
    o.append(T(PW - 10 - wdt / 2, PH - 19, who, 11, "#fff", "middle", "bold"))
    o.append(content)
    if note:
        o.append(TL(14, PH - 18 - 15 * (len(note) - 1), note, 11.5, 15, color=GREY, style='font-style="italic"'))
    return "".join(o)


def grid(name, title, subtitle, panels, cols=4):
    rows = (len(panels) + cols - 1) // cols
    W = 2 * M + cols * PW + (cols - 1) * GAP
    H = 110 + rows * PH + (rows - 1) * GAP + M
    b = [T(M, 50, title, 26, INK, "start", "bold", SERIF), T(M, 78, subtitle, 14, GREY)]
    # legend
    lx = W - M - 330
    for k, (lab, col) in enumerate(WHO.items()):
        b.append(f'<rect x="{lx + k*110}" y="62" width="14" height="14" rx="7" fill="{col}"/>')
        b.append(T(lx + k * 110 + 20, 74, lab, 12, INK))
    for idx, p in enumerate(panels):
        r, c = divmod(idx, cols)
        b.append(g(M + c * (PW + GAP), 100 + r * (PH + GAP), 1, p))
    save(name, svg(W, H, "".join(b), title))


def foam_cone(tx, ty, bx1, bx2, by, fill="#FFFFFF"):
    return f'<polygon points="{tx},{ty} {bx1},{by} {bx2},{by}" fill="{fill}" stroke="#C9C9C9" stroke-width="1.5"/>'


# =====================================================================
# 3. Gnome steps
# =====================================================================
def gnome_steps():
    P = []
    # 1 cut donuts + ring
    c = donut(80, 125, 42, 17) + donut(205, 125, 42, 17)
    c += T(80, 185, "Ø 50 mm", 12, INK, "middle", "bold") + T(205, 185, "hole Ø 20 mm", 12, INK, "middle", "bold")
    c += f'<rect x="50" y="205" width="48" height="62" fill="{CARD}" stroke="#A68A64"/>'
    c += f'<ellipse cx="74" cy="205" rx="24" ry="7" fill="#E6CFA8" stroke="#A68A64"/>'
    c += L(44, 228, 104, 228, RED, 2, 'stroke-dasharray="5 4"') + scissors(118, 226, 0.6, 90)
    c += arrow(135, 240, 175, 240)
    c += f'<ellipse cx="215" cy="240" rx="26" ry="8" fill="none" stroke="#A68A64" stroke-width="9"/>'
    c += T(215, 266, "2 cm ring", 12, INK, "middle")
    P.append(panel(1, ["Cut 2 card donuts +", "a 2 cm tube ring"], "KIDS", c))
    # 2 wrap
    c = wrapped_donut(130, 160, 68, 24, 110) + yarn_ball(240, 240, 20)
    c += f'<path d="M198,175 Q230,200 236,222" stroke="{RED}" stroke-width="2.5" fill="none"/>'
    c += f'<path d="M60,90 A95,95 0 0,1 200,80" fill="none" stroke="{INK}" stroke-width="2" marker-end="url(#arr)"/>'
    P.append(panel(2, ["Stack donuts, wrap yarn", "through the hole (~90×)"], "KIDS", c,
                   ["Wrap until the hole is", "almost closed."]))
    # 3 cut + tie
    c = wrapped_donut(85, 150, 52, 18, 90) + scissors(85, 98, 0.75, 0)
    c += arrow(150, 150, 185, 150) + pompom(232, 150, 36)
    c += f'<path d="M232,150 Q226,200 236,250" stroke="{DWOOD}" stroke-width="2.5" fill="none"/>'
    c += T(232, 268, "25 cm jute tail", 12, INK, "middle")
    P.append(panel(3, ["Cut between the discs,", "tie tight with jute"], "ADULT", c,
                   ["Trim round to Ø 4 cm."]))
    # 4 wind cone
    c = foam_cone(145, 80, 95, 195, 270)
    c += '<polygon points="145,80 115,200 175,200" fill="url(#ribH)"/>'
    c += f'<path d="M174,198 Q215,205 228,228" stroke="{RED}" stroke-width="2.5" fill="none"/>' + yarn_ball(240, 240, 18)
    c += glue_dot(145, 86) + L(150, 86, 196, 86, GREY, 1) + T(200, 90, "glue dot", 12, GREY)
    c += f'<path d="M100,170 Q145,190 190,170" fill="none" stroke="{INK}" stroke-width="2" marker-end="url(#arr)"/>'
    c += L(82, 230, 82, 270, GREY, 1.2, 'marker-start="url(#arr)" marker-end="url(#arr)"') + TL(16, 236, ["stop 4 cm", "above the", "bottom"], 11, color=GREY)
    P.append(panel(4, ["Wind yarn round the", "cone in tight rows"], "KIDS + ADULT", c))
    # 5 cuff ring
    c = wrapped_donut(75, 135, 40, 24, 70)
    c += foam_cone(205, 95, 168, 242, 270) + '<polygon points="205,95 175,240 235,240" fill="url(#ribH)"/>'
    c += '<rect x="163" y="228" width="84" height="30" rx="11" fill="url(#ribV)" stroke-dasharray="4 3" stroke="#555"/>'
    c += arrow(110, 160, 165, 228, INK, 2, 0.25)
    c += TL(16, 246, ["Wrap like a pom-pom,", "don't cut → ribbed cuff"], 12, color="#555")
    P.append(panel(5, ["Wrap the tube ring,", "slide it on as the cuff"], "KIDS + ADULT", c))
    # 6 beard
    c = '<polygon points="160,80 128,200 192,200" fill="url(#ribH)"/>' + '<rect x="118" y="188" width="84" height="30" rx="11" fill="url(#ribV)"/>'
    c += f'<path d="M126,224 C120,250 140,272 160,282 C180,272 200,250 194,224 Z" fill="{CREAM}" stroke="#D8C8AC"/>'
    c += glue_dot(140, 222, 4) + glue_dot(160, 224, 4) + glue_dot(180, 222, 4)
    c += f'<path d="M40,110 C34,160 50,200 70,215 C90,200 106,160 100,110 Z" fill="{CREAM}" stroke="#D8C8AC"/>'
    c += arrow(100, 170, 128, 236, INK, 2, -0.2)
    c += L(228, 222, 228, 282, GREY, 1.2, 'marker-start="url(#arr)" marker-end="url(#arr)"') + TL(236, 248, ["10–12", "cm"], 12, color=GREY)
    c += TL(22, 245, ["5 g roving,", "comb fluffy"], 12, color="#555")
    P.append(panel(6, ["Glue the beard tuft", "under the front of cuff"], "KIDS + ADULT", c,
                   ["Kids fluff, adult glues."]))
    # 7 nose + pin
    c = f'<path d="M60,170 C55,240 110,285 145,290 C180,285 235,240 230,170 Z" fill="{CREAM}"/>'
    c += '<rect x="30" y="90" width="230" height="80" rx="24" fill="url(#ribV)"/><rect x="30" y="90" width="230" height="80" rx="24" fill="url(#shade)"/>'
    c += bead(145, 200, 30) + penguin_pin(215, 128, 30)
    c += TL(18, 262, ["Ø 20 mm bead,", "hole facing in"], 12, color="#555")
    c += T(282, 200, "felt pin", 12, "#555", "end")
    P.append(panel(7, ["Glue nose bead under", "the cuff, pin the badge"], "ADULT", c))
    # 8 base
    c = f'<polygon points="40,90 130,90 98,130 72,130" fill="#B8BEC6" stroke="#8C949E"/>'
    c += f'<rect x="78" y="130" width="14" height="22" fill="#B8BEC6"/>'
    for k in range(14):
        c += C(70 + (k * 37) % 30, 100 + (k * 13) % 22, 2.2, "#FBF5E6", 'stroke="#D8CDB5" stroke-width="0.6"')
    c += f'<rect x="45" y="158" width="80" height="110" rx="18" fill="url(#feltP)"/>'
    c += T(85, 220, "80 g", 14, "#fff", "middle", "bold") + T(85, 237, "rice", 12, "#fff", "middle")
    c += arrow(132, 210, 168, 210)
    ss = 0.32
    c += g(225 - 100 * ss, 270 - 442 * ss, ss, gnome())
    P.append(panel(8, ["Shelf version: rice-filled", "felt base, glued under"], "KIDS + ADULT", c,
                   ["Kids funnel rice;", "adult glues it shut."]))
    grid("p1-gnome-steps.svg", "Product 1 · Gnome: step by step",
         "Build in batches of 10: do one step for all 10 gnomes before the next step.", P)


# =====================================================================
# 4. Fork pom-poms (used by P2-P5)
# =====================================================================
def fork(x, y):
    o = f'<rect x="{x-12}" y="{y+95}" width="24" height="100" rx="10" fill="#B8BEC6" stroke="#8C949E"/>'
    o += f'<rect x="{x-32}" y="{y+70}" width="64" height="30" rx="12" fill="#B8BEC6" stroke="#8C949E"/>'
    for k in range(4):
        o += f'<rect x="{x-30+k*17}" y="{y}" width="8" height="85" rx="4" fill="#B8BEC6" stroke="#8C949E"/>'
    return o


def fork_steps():
    P = []
    wraps = "".join(L(98, 120 + k * 1.6, 192, 120 + k * 1.6, RED if k % 2 else DRED, 2.2) for k in range(28))
    c = fork(145, 65) + wraps
    c += f'<path d="M192,140 Q230,160 238,210" stroke="{RED}" stroke-width="2.5" fill="none"/>' + yarn_ball(245, 225, 18)
    P.append(panel(1, ["Wrap yarn ~40× around", "the fork tines"], "KIDS", c))
    c = fork(145, 65) + wraps
    c += f'<path d="M145,95 L145,190 M137,95 Q120,140 137,190" stroke="{DWOOD}" stroke-width="3" fill="none"/>'
    c += f'<path d="M145,95 C160,80 175,85 190,70 M137,95 C120,80 110,85 95,70" stroke="{DWOOD}" stroke-width="3" fill="none"/>'
    c += C(141, 94, 6, DWOOD)
    P.append(panel(2, ["Thread a tie through", "the middle gap, knot tight"], "KIDS", c,
                   ["Use jute if this pom-pom", "goes on a garland."]))
    c = ""
    for side in (-1, 1):
        for k in range(14):
            yy = 120 + k * 4
            c += f'<path d="M145,{yy+10} Q{145+side*70},{yy-20+k*2} {145+side*60},{yy+40}" fill="none" stroke="{RED}" stroke-width="2.2"/>'
    c += f'<rect x="139" y="110" width="12" height="80" rx="5" fill="{DWOOD}"/>'
    c += scissors(70, 175, 0.8, -90) + scissors(220, 175, 0.8, 90)
    P.append(panel(3, ["Slide off the fork,", "cut the loops both sides"], "KIDS", c))
    c = pompom(145, 165, 48) + f'<path d="M145,165 Q130,230 120,270 M145,165 Q160,230 172,270" stroke="{DWOOD}" stroke-width="2.5" fill="none"/>'
    c += T(145, 100, "Ø 2.5–3 cm", 13, GREY, "middle", "bold")
    P.append(panel(4, ["Fluff & trim round:", "mini pom-pom done"], "KIDS", c,
                   ["Keep the tie tails", "for gluing or tying."]))
    grid("fork-pompom-steps.svg", "Mini pom-poms with a fork (Products 2–5)",
         "No tools to buy. Make all the mini pom-poms at the start of the session.", P)


# =====================================================================
# 5. Pine-cone gnome steps
# =====================================================================
def sector(cx, cy, r, a1, a2):
    x1, y1 = cx + r * cos(radians(a1)), cy + r * sin(radians(a1))
    x2, y2 = cx + r * cos(radians(a2)), cy + r * sin(radians(a2))
    return f"M{cx},{cy} L{x1:.1f},{y1:.1f} A{r},{r} 0 0,1 {x2:.1f},{y2:.1f} Z"


def pinecone_steps():
    P = []
    c = f'<rect x="25" y="80" width="240" height="160" rx="6" fill="{RED2}"/>'
    c += f'<path d="{sector(45, 95, 120, 5, 95)}" fill="none" stroke="#fff" stroke-width="2" stroke-dasharray="6 4"/>'
    c += f'<path d="{sector(255, 228, 120, 185, 275)}" fill="none" stroke="#fff" stroke-width="2" stroke-dasharray="6 4"/>'
    c += scissors(140, 150, 0.8, 45)
    P.append(panel(1, ["Trace the hat wedge", "on red felt, cut out"], "KIDS", c,
                   ["Template page 1:", "100° wedge, r = 65 mm."]))
    c = f'<polygon points="145,80 105,230 185,230" fill="{RED2}"/><polygon points="145,80 105,230 185,230" fill="url(#shade)"/>'
    c += L(145, 80, 160, 230, DRED, 2, 'stroke-dasharray="5 4"') + glue_dot(152, 150, 5) + glue_dot(156, 190, 5)
    c += f'<path d="M60,200 A70,40 0 0,0 230,200" fill="none" stroke="{INK}" stroke-width="2" marker-end="url(#arr)"/>'
    c += pompom(145, 80, 12)
    P.append(panel(2, ["Roll into a cone, glue", "seam + mini pom-pom"], "ADULT", c))
    c = f'<ellipse cx="160" cy="200" rx="52" ry="62" fill="#6B4423"/>'
    for row in range(8):
        yy = 150 + row * 13
        span = 50 * max(0.0, 1 - ((yy - 200) / 64) ** 2) ** 0.5
        x = 160 - span + 9 + (0 if row % 2 else 9)
        while x < 160 + span - 6:
            c += f'<path d="M{x-9:.1f},{yy} Q{x:.1f},{yy+15} {x+9:.1f},{yy} Z" fill="#8B5A2B" stroke="#4E3219"/>'
            x += 18
    c += f'<path d="M118,150 C114,190 136,228 160,244 C184,228 206,190 202,150 Z" fill="{CREAM}" stroke="#D8C8AC"/>'
    c += glue_dot(140, 150, 4) + glue_dot(180, 150, 4)
    c += TL(16, 88, ["Pine cone point faces DOWN.", "Beard: 1.5 g roving, fluffed."], 12, color="#555")
    P.append(panel(3, ["Glue a beard tuft to", "the top of the pine cone"], "KIDS + ADULT", c))
    c = g(145 - 60 * 1.15, 72, 1.15, pinecone_gnome())
    c += T(240, 140, "Ø 12 mm", 11, GREY, "middle") + T(240, 154, "bead nose", 11, GREY, "middle")
    P.append(panel(4, ["Hat on, bead nose under", "the brim, jute loop"], "ADULT", c,
                   ["Pack 3 per bag:", "'Gnome family €10'"]))
    grid("p2-pinecone-gnome-steps.svg", "Product 2 · Mini Pine-Cone Gnome: step by step",
         "About 8 minutes per gnome on an assembly line. Foraged cones: bake 30 min at ~95 °C first (adult).", P)


# =====================================================================
# 6. Jute tree steps
# =====================================================================
def tree_steps():
    P = []
    c = foam_cone(145, 80, 90, 200, 270)
    c += f'<path d="M92,262 Q145,276 198,262" stroke="{DWOOD}" stroke-width="5" fill="none"/>'
    c += glue_dot(96, 262, 6) + f'<path d="M198,262 Q240,250 245,215" stroke="{DWOOD}" stroke-width="3" fill="none"/>'
    c += C(245, 205, 16, JUTE, f'stroke="{DWOOD}" stroke-width="2"')
    c += TL(20, 110, ["Hot-glue the jute", "end at the bottom"], 12, color="#555")
    P.append(panel(1, ["Glue the jute start", "to the foam cone base"], "ADULT", c))
    c = foam_cone(145, 80, 90, 200, 270)
    c += '<polygon points="145,80 90,270 200,270" fill="url(#juteP)" clip-path="inset(0 0 0 0)"/>'
    c = foam_cone(145, 80, 90, 200, 270)
    c += '<polygon points="113.2,190 176.8,190 200,270 90,270" fill="url(#juteP)"/>'
    c += '<polygon points="123.3,155 166.7,155 176.8,190 113.2,190" fill="#BFE3F2" fill-opacity="0.7"/>'
    c += f'<rect x="210" y="105" width="12" height="60" rx="4" fill="{DWOOD}" transform="rotate(35 216 135)"/>'
    c += f'<rect x="185" y="150" width="20" height="22" rx="3" fill="#EEE" transform="rotate(35 195 160)"/>'
    c += f'<path d="M205,240 Q235,190 205,140" fill="none" stroke="{INK}" stroke-width="2" marker-end="url(#arr)"/>'
    c += TL(16, 120, ["Brush PVA on a", "5 cm band, wind", "jute up, no gaps"], 12, color="#555")
    c = g(0, -16, 1, c)
    P.append(panel(2, ["Brush glue + wind jute", "upwards, band by band"], "KIDS", c,
                   ["Let dry 30 min:", "thread garlands meanwhile."]))
    c = '<polygon points="145,95 90,270 200,270" fill="url(#juteP)"/>' + glue_dot(145, 95, 5)
    c += star(145, 70, 22, "url(#woodG)", DWOOD) + arrow(200, 60, 172, 68, INK, 2)
    c += T(205, 64, "wooden star", 12, "#555")
    P.append(panel(3, ["Glue the wooden star", "on the tip"], "ADULT", c))
    c = g(130 - 70 * 0.85, 62, 0.85, jute_tree())
    c += TL(212, 150, ["5 mini", "pom-poms", "+ 3 beads"], 11, color="#555")
    P.append(panel(4, ["Decorate, glue a felt", "disc underneath"], "KIDS + ADULT", c, ["green felt", "base Ø 7 cm"]))
    grid("p3-jute-tree-steps.svg", "Product 3 · Jute-Wrapped Mini Tree: step by step",
         "About 15 minutes per tree. Kids wrap over white PVA school glue; hot glue only at the ends and for decorations.", P)


# =====================================================================
# 7. Garland diagram
# =====================================================================
def garland_diagram():
    W, H = 1280, 560
    b = [T(M, 50, "Product 4 · Wooden Bead & Pom-Pom Garland: pattern card", 26, INK, "start", "bold", SERIF),
         T(M, 78, "Print this, lay it on the table, and kids copy it bead by bead. 1.4 m jute → 1.2 m garland.", 14, GREY)]
    b.append(f'<rect x="{M}" y="100" width="{W-2*M}" height="170" rx="16" fill="#fff" stroke="{LINE}" filter="url(#sh)"/>')
    y = 185
    x1, x2 = 90, W - 90
    b.append(L(x1, y, x2, y, DWOOD, 3))
    b.append(star(x1 - 20, y, 20, GREEN, "#203A24") + star(x2 + 20, y, 20, GREEN, "#203A24"))
    seq = ["B", "B", "B", "P"] * 3 + ["B", "B", "B", "P"]
    start, end = 230, W - 230
    step = (end - start) / (len(seq) - 1)
    for i, it in enumerate(seq):
        x = start + i * step
        b.append(bead(x, y, 14) if it == "B" else pompom(x, y, 22))
        if it == "B" and seq[i - 1] != "B":
            b.append(C(x - 20, y, 3.5, DWOOD))
        if it == "B" and (i + 1 == len(seq) or seq[i + 1] != "B"):
            b.append(C(x + 20, y, 3.5, DWOOD))
    b.append(L(x1, 230, start - 20, 230, GREY, 1.2, 'marker-start="url(#arr)" marker-end="url(#arr)"'))
    b.append(T((x1 + start - 20) / 2, 252, "15 cm free", 12, GREY, "middle"))
    b.append(L(end + 20, 230, x2, 230, GREY, 1.2, 'marker-start="url(#arr)" marker-end="url(#arr)"'))
    b.append(T((end + 20 + x2) / 2, 252, "15 cm free", 12, GREY, "middle"))
    b.append(T(W / 2, 135, "3 beads → 1 pom-pom → repeat ×4  (12 beads, 4 pom-poms) · felt star glued at each end", 15, INK, "middle", "bold"))
    # detail boxes
    bw = (W - 2 * M - 2 * GAP) / 3
    details = []
    c = f'<path d="M30,140 Q120,120 200,140" stroke="{DWOOD}" stroke-width="4" fill="none"/>'
    c += f'<rect x="196" y="128" width="50" height="22" rx="4" fill="#D9D9D9" stroke="#AAA" transform="rotate(10 220 139)"/>'
    c += TL(30, 200, ["Wrap 3 cm of tape round the jute end:", "it becomes a stiff 'needle' that goes", "through beads and pom-pom centres."], 13, color="#555")
    details.append(("Tape needle (adult prep)", c))
    c = L(30, 140, 340, 140, DWOOD, 3)
    for k, x in enumerate([130, 160, 190]):
        c += bead(x, 140, 14)
    c += f'<path d="M108,140 c-4,-10 8,-12 6,0 c-2,10 -10,6 -6,0" fill="none" stroke="{DWOOD}" stroke-width="3"/>'
    c += f'<path d="M212,140 c4,-10 -8,-12 -6,0 c2,10 10,6 6,0" fill="none" stroke="{DWOOD}" stroke-width="3"/>'
    c += pompom(270, 140, 22)
    c += TL(30, 200, ["Tie a simple knot before and after each", "group of 3 beads so they don't slide.", "Older kids (9+) do the knots."], 13, color="#555")
    details.append(("Knots stop sliding", c))
    c = f'<rect x="60" y="80" width="120" height="110" rx="6" fill="#EAF6FB" fill-opacity="0.6" stroke="#9CC9DC" stroke-width="1.5"/>'
    for r_ in (40, 30, 20):
        c += f'<circle cx="120" cy="140" r="{r_}" fill="none" stroke="{DWOOD}" stroke-width="3"/>'
    c += bead(155, 120, 7) + bead(92, 160, 7) + pompom(120, 104, 9) + pompom(120, 178, 9)
    c += f'<rect x="200" y="100" width="60" height="38" rx="5" fill="{CARD}" transform="rotate(-8 230 119)"/>'
    c += T(230, 124, "€6", 14, INK, "middle", "bold") + L(180, 110, 205, 112, DWOOD, 1.5)
    c += TL(30, 225, ["Coil round 3 fingers into a cellophane", "bag + kraft tag."], 13, color="#555")
    details.append(("Coil & bag", c))
    for k, (ttl, c) in enumerate(details):
        x = M + k * (bw + GAP)
        b.append(g(x, 290, 1, f'<rect width="{bw}" height="250" rx="16" fill="#fff" stroke="{LINE}" filter="url(#sh)"/>' +
                   T(20, 34, ttl, 16, INK, "start", "bold") + c))
    save("p4-garland-pattern.svg", svg(W, H, "".join(b), "Garland pattern card"))


# =====================================================================
# 8. Stocking steps
# =====================================================================
STOCK_BODY = "M30,46 L94,46 L94,118 C94,140 106,146 122,146 C148,146 150,188 120,188 L64,188 C40,188 30,170 30,148 Z"


def stocking_steps():
    P = []
    c = g(70, 50, 1.05, f'<path d="{STOCK_BODY}" fill="{DRED}"/>')
    c += g(60, 40, 1.05, f'<path d="{STOCK_BODY}" fill="{RED}" stroke="#fff" stroke-width="2" stroke-dasharray="6 4"/>')
    c += scissors(220, 250, 0.8, 120)
    P.append(panel(1, ["Trace template on 2", "stacked layers, cut"], "KIDS", c, ["2 stacked layers =", "an identical pair."]))
    c = g(55, 35, 1.15, f'<path d="{STOCK_BODY}" fill="{RED}"/>' +
          '<path d="M38,56 L38,148 C38,166 46,180 64,180 L120,180 C140,180 140,154 122,154 C102,154 86,146 86,118 L86,56" '
          'fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-dasharray="0 11.5"/>')
    c += f'<rect x="205" y="70" width="60" height="26" rx="8" fill="#5C6670"/><rect x="215" y="96" width="40" height="40" rx="6" fill="#8C949E"/>'
    c += T(150, 74, "top stays open", 12, GREY, "middle")
    P.append(panel(2, ["Punch holes ~1 cm", "apart (top open)"], "KIDS + ADULT", c,
                   ["Paper-clip the 2 layers", "together while punching."]))
    c = f'<rect x="40" y="80" width="150" height="190" fill="{RED}"/><rect x="48" y="80" width="150" height="190" fill="{DRED}" fill-opacity="0.35"/>'
    c += L(190, 80, 190, 270, DRED, 2)
    for k in range(6):
        yy = 95 + k * 30
        c += C(172, yy, 4, "#fff")
        c += f'<path d="M172,{yy} C200,{yy} 205,{yy+15} 198,{yy+22}" fill="none" stroke="{CREAM}" stroke-width="4" stroke-linecap="round"/>'
        c += f'<path d="M198,{yy+22} C190,{yy+28} 180,{yy+30} 172,{yy+30}" fill="none" stroke="{CREAM}" stroke-width="3" stroke-dasharray="3 3" stroke-opacity="0.8"/>'
    c += f'<rect x="164" y="268" width="16" height="10" rx="2" fill="#D9D9D9"/>'
    c += TL(205, 120, ["over the", "edge, in", "the next", "hole"], 12, color="#555")
    c = g(0, -14, 1, c)
    P.append(panel(3, ["Whip-stitch: lace yarn", "over the edge, hole by hole"], "KIDS", c,
                   ["Taped yarn end = needle.", "Adult knots both ends."]))
    c = g(140 - 88 * 0.95, 80, 0.95, stocking())
    c += TL(212, 110, ["white felt", "cuff +", "bead button"], 11, color="#555")
    P.append(panel(4, ["Glue cuff, bead & loop;", "add a candy cane"], "ADULT", c,
                   ["Tag: 'To: ___ From: ___'"]))
    grid("p5-stocking-steps.svg", "Product 5 · Felt Mini Stocking: step by step",
         "About 12 minutes per stocking. No needles: a hole punch and taped yarn do the job.", P)


# =====================================================================
# 9. Printable templates (true scale, mm)
# =====================================================================
def mmsvg(body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297" '
            f'font-family="{SANS}"><title>{title}</title><rect width="210" height="297" fill="#fff"/>{body}</svg>')


def mt(x, y, s, size=3.2, anchor="start", weight="normal", color=INK):
    return T(x, y, s, size, color, anchor, weight)


def scale_bar(y=24):
    o = L(15, y, 65, y, INK, 0.5) + L(15, y - 2, 15, y + 2, INK, 0.5) + L(65, y - 2, 65, y + 2, INK, 0.5)
    o += mt(70, y + 1.2, "← must measure exactly 50 mm (print at 100% / 'Actual size')", 3)
    return o


def cut(d, extra=""):
    return f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="0.4" {extra}/>'


def circ(cx, cy, r, dash=False):
    d = 'stroke-dasharray="1.5 1"' if dash else ""
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{INK}" stroke-width="0.4" {d}/>'


def templates():
    b = [mt(15, 14, "Christmas Bazaar · Templates page 1", 6, weight="bold"), scale_bar()]
    for cx in (42, 102):
        b.append(circ(cx, 62, 25) + circ(cx, 62, 10))
    b.append(mt(72, 96, "P1 pom-pom donuts · Ø 50 mm, hole Ø 20 mm · cut 2 from cereal-box card", 3.2, "middle"))
    for (cx, cy) in [(150, 47), (185, 47), (150, 80), (185, 80)]:
        b.append(circ(cx, cy, 15))
    b.append(mt(167.5, 103, "P1 'JOY' pin discs · Ø 30 mm (white felt)", 3.2, "middle"))
    b.append(f'<path d="{sector(25, 115, 65, -10, 90)}" fill="none" stroke="{INK}" stroke-width="0.4"/>')
    b.append(f'<path d="{sector(25, 115, 65, 80, 90)}" fill="#EEE" stroke="none"/>')
    b.append(mt(37, 176, "glue overlap 5 mm", 2.6, color=GREY))
    b.append(mt(25, 192, "P2 mini-gnome hat · r 65 mm, 100° (red felt, 1 per gnome)", 3.2))
    b.append(circ(150, 150, 35))
    b.append(mt(150, 192, "P3 tree base disc · Ø 70 mm (green felt)", 3.2, "middle"))
    b.append(star(45, 240, 30, "none", INK, sw=0.4))
    b.append(mt(45, 280, "P4 garland star · 60 mm (green felt, 2 per garland)", 3.2, "middle"))
    b.append(mt(130, 225, "Strip guide for P1 cuff ring:", 3.4, weight="bold"))
    b.append(f'<rect x="130" y="230" width="60" height="20" fill="none" stroke="{INK}" stroke-width="0.4"/>')
    b.append(mt(130, 256, "Cut a 20 mm ring from a toilet-roll tube", 3))
    b.append(mt(130, 261, "(mark the height with this strip).", 3))
    b.append(mt(15, 290, "Solid line = cut line. Grey area = glue overlap.", 3, color=GREY))
    save("templates-page1.svg", mmsvg("".join(b), "Templates page 1"))

    k = 120 / 142
    b = [mt(15, 14, "Christmas Bazaar · Templates page 2", 6, weight="bold"), scale_bar()]
    b.append(g(15 - 30 * k + 5, 40 - 46 * k, k, f'<path d="{STOCK_BODY}" fill="none" stroke="{INK}" stroke-width="{0.4/k:.2f}"/>'
               '<path d="M38,56 L38,148 C38,166 46,180 64,180 L120,180 C140,180 140,154 122,154 C102,154 86,146 86,118 L86,56" '
               f'fill="none" stroke="{INK}" stroke-width="{2.2/k:.2f}" stroke-linecap="round" stroke-dasharray="0 {11.8/k:.2f}"/>'))
    b.append(mt(15, 172, "P5 stocking · 120 mm tall · cut 2 per stocking (red felt 1 mm)", 3.2))
    b.append(mt(15, 177, "Dots = hole-punch positions (~1 cm apart). Top edge stays open.", 3, color=GREY))
    b.append(f'<rect x="15" y="190" width="80" height="25" fill="none" stroke="{INK}" stroke-width="0.4"/>')
    b.append(mt(15, 222, "P5 cuff · 25 × 80 mm (white felt 3 mm)", 3.2))
    b.append(f'<rect x="118" y="40" width="80" height="150" fill="none" stroke="{INK}" stroke-width="0.4"/>')
    b.append(f'<rect x="118" y="40" width="80" height="8" fill="#EEE"/>')
    b.append(mt(158, 46, "glue overlap", 2.6, "middle", color=GREY))
    b.append(mt(158, 198, "P1 weighted base · 80 × 150 mm", 3.2, "middle"))
    b.append(mt(158, 203, "(red felt 2 mm) roll into a tube,", 3, "middle"))
    b.append(mt(158, 208, "glue, fill with 80 g rice", 3, "middle"))
    b.append(mt(15, 290, "Tip: copy templates onto cereal-box card so kids can trace them many times.", 3, color=GREY))
    save("templates-page2.svg", mmsvg("".join(b), "Templates page 2"))


# =====================================================================
# 10. Workshop stations & booth layout
# =====================================================================
def stations():
    W, H = 1280, 430
    b = [T(M, 50, "Workshop layout: 4 stations, batches of 10", 26, INK, "start", "bold", SERIF),
         T(M, 78, "Work flows left to right. Hot glue lives ONLY at station C (adult zone).", 14, GREY)]
    data = [("A", "Cut & Prep", "KIDS", ["trace templates", "cut felt & card", "cut tube rings"], ["safety scissors", "templates", "felt, card"]),
            ("B", "Wrap & Thread", "KIDS", ["pom-poms", "yarn/jute wrap", "threading, lacing"], ["yarn, jute", "beads, forks", "PVA + brushes"]),
            ("C", "Glue & Assemble", "ADULT", ["all hot glue", "knife cuts, knots", "final assembly"], ["2 glue guns on tiles", "cold-water bowl", "craft knife"]),
            ("D", "Finish & Pack", "KIDS", ["draw JOY pins", "write tags, bag", "price & QC"], ["markers, tags", "cellophane bags", "price stickers"])]
    bw = (W - 2 * M - 3 * 40) / 4
    for k, (lt, name, who, tasks, kit) in enumerate(data):
        x = M + k * (bw + 40)
        col = WHO[who]
        b.append(f'<rect x="{x}" y="105" width="{bw}" height="290" rx="18" fill="#fff" stroke="{col if who=="ADULT" else LINE}" '
                 f'stroke-width="{3 if who=="ADULT" else 1}" filter="url(#sh)"/>')
        b.append(C(x + 36, 143, 22, col) + T(x + 36, 151, lt, 22, "#fff", "middle", "bold"))
        b.append(T(x + 68, 140, name, 19, INK, "start", "bold"))
        b.append(T(x + 68, 160, who + (" only" if who == "ADULT" else " (6–12)"), 12, col, "start", "bold"))
        # table
        b.append(f'<rect x="{x+20}" y="182" width="{bw-40}" height="70" rx="8" fill="{CARD}" fill-opacity="0.45" stroke="#C4A57B"/>')
        for j in range(3):
            b.append(C(x + 50 + j * (bw - 100) / 2, 274, 11, col, 'fill-opacity="0.85"'))
        if who == "ADULT":
            b.append(f'<rect x="{x+40}" y="200" width="40" height="30" rx="4" fill="#E9E1D3"/>' +
                     f'<rect x="{x+48}" y="194" width="30" height="16" rx="5" fill="{AMBER}"/>')
            b.append(f'<rect x="{bw+x-90}" y="200" width="40" height="30" rx="4" fill="#E9E1D3"/>' +
                     f'<rect x="{bw+x-82}" y="194" width="30" height="16" rx="5" fill="{AMBER}"/>')
        b.append(T(x + 20, 312, "Tasks", 13, INK, "start", "bold"))
        b.append(TL(x + 20, 330, ["• " + t for t in tasks], 12.5, 17, color="#444"))
        b.append(T(x + bw * 0.55, 312, "Kit", 13, INK, "start", "bold"))
        b.append(TL(x + bw * 0.55, 330, kit, 12.5, 17, color="#444"))
        if k < 3:
            b.append(arrow(x + bw + 6, 270, x + bw + 34, 270, INK, 3))
    save("workshop-stations.svg", svg(W, H, "".join(b), "Workshop stations"))


def booth():
    W, H = 1280, 520
    b = [T(M, 50, "Bazaar booth plan (top-down)", 26, INK, "start", "bold", SERIF),
         T(M, 78, "Gnomes high at the back, €4 impulse items at the front edge, stockings by the cash box.", 14, GREY)]
    tx, ty, tw, th = 200, 150, 880, 300
    b.append(f'<rect x="{tx}" y="{ty}" width="{tw}" height="{th}" rx="10" fill="#fff" stroke="#BBB" stroke-width="2"/>')
    b.append(f'<rect x="{tx}" y="{ty+th-70}" width="{tw}" height="70" fill="#E9F0E9"/>')
    b.append(T(tx + tw / 2, ty + th + 40, "VISITORS / AISLE  ↑", 16, GREY, "middle", "bold"))
    b.append(T(tx + tw / 2, ty - 50, "BACK WALL / helpers", 14, GREY, "middle", "bold"))
    # back riser
    b.append(f'<rect x="{tx+30}" y="{ty+20}" width="420" height="90" rx="8" fill="{CARD}" fill-opacity="0.6" stroke="#B9976A"/>')
    b.append(TL(tx + 45, ty + 55, ["Raised crates:", "gnome family", "(3 heights)"], 13, weight="bold"))
    for k, sc in enumerate([0.12, 0.15, 0.18]):
        b.append(g(tx + 230 + k * 65, ty + 106 - 442 * sc, sc, gnome(loop=False)))
    # hanging line
    b.append(f'<path d="M{tx+480},{ty+15} Q{tx+660},{ty+45} {tx+850},{ty+15}" stroke="{DWOOD}" stroke-width="3" fill="none"/>')
    b.append(C(tx + 480, ty + 15, 6, "#777") + C(tx + 850, ty + 15, 6, "#777"))
    for k in range(5):
        x = tx + 515 + k * 70
        if k % 2:
            b.append(g(x - 12, ty + 25, 0.2, pinecone_gnome(False)))
        else:
            b.append(g(x - 16, ty + 28, 0.2, stocking(loop=False)))
    b.append(T(tx + 665, ty + 100, "Twine line: stockings + pine-cone gnomes", 13, INK, "middle", "bold"))
    # trees middle
    for k in range(4):
        b.append(g(tx + 60 + k * 50, ty + 125, 0.32, jute_tree()))
    b.append(T(tx + 160, ty + 215, "Jute trees + 'Scandi Corner' bundle €16", 13, INK, "middle", "bold"))
    # garland draped on front edge
    b.append(garland(tx + 40, ty + th - 50, 400, 12))
    b.append(T(tx + 240, ty + th - 5, "Unbagged garland draped along the front", 12, INK, "middle"))
    # impulse bowl & cash
    b.append(f'<ellipse cx="{tx+600}" cy="{ty+th-38}" rx="70" ry="24" fill="{CARD}" stroke="#B9976A"/>')
    b.append(T(tx + 600, ty + th - 33, "€4 basket", 13, INK, "middle", "bold"))
    b.append(f'<rect x="{tx+720}" y="{ty+170}" width="130" height="70" rx="8" fill="#5C6670"/>')
    b.append(T(tx + 785, ty + 202, "CASH BOX", 13, "#fff", "middle", "bold"))
    b.append(T(tx + 785, ty + 222, "+ card QR sign", 11, "#fff", "middle"))
    b.append(f'<rect x="{tx+690}" y="{ty+160}" width="26" height="34" rx="4" fill="#DCEAF0" stroke="#9CC9DC"/>')
    b.append(T(tx + 640, ty + 162, "stocking jar", 11, INK, "end"))
    b.append(T(tx + 640, ty + 176, "'teacher gift'", 11, INK, "end"))
    # sign
    b.append(f'<rect x="{tx+tw+30}" y="{ty}" width="150" height="200" rx="8" fill="{RED}"/>')
    b.append(TL(tx + tw + 105, ty + 40, ["Handmade", "by Class __", "", "All profit to", "[charity]", "", "photo of kids", "working"], 14, 20,
                color="#fff", anchor="middle", weight="bold"))
    b.append(f'<rect x="{30}" y="{ty}" width="150" height="250" rx="8" fill="#fff" stroke="{LINE}"/>')
    b.append(TL(105, ty + 30, ["PRICE LADDER", "€4  pocket money", "€6  gift", "€10 3 gnomes", "€12 shelf gnome", "€16 gnome+tree"], 13, 30,
                anchor="middle", weight="bold"))
    save("booth-layout.svg", svg(W, H, "".join(b), "Booth layout"))


if __name__ == "__main__":
    lineup(); gnome_anatomy(); gnome_steps(); fork_steps(); pinecone_steps(); tree_steps()
    garland_diagram(); stocking_steps(); templates(); stations(); booth()

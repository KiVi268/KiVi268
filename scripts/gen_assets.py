#!/usr/bin/env python3
"""Generates the monochrome SVG assets for the KiVi268 profile README."""
import math, os, re, sys

OUT = "assets"
MONO = "'JetBrains Mono','Fira Code',Consolas,'DejaVu Sans Mono',monospace"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ---------------------------------------------------------------- banner
def banner():
    W, H = 1200, 400
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
         '<defs>',
         '<pattern id="g1" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="#161616" stroke-width="1"/></pattern>',
         '<pattern id="g2" width="100" height="100" patternUnits="userSpaceOnUse"><path d="M100 0H0V100" fill="none" stroke="#222" stroke-width="1"/></pattern>',
         '<radialGradient id="vig" cx="50%" cy="50%" r="75%"><stop offset="55%" stop-color="#000" stop-opacity="0"/><stop offset="100%" stop-color="#000" stop-opacity=".85"/></radialGradient>',
         '</defs>',
         f'<rect width="{W}" height="{H}" fill="#070707"/>',
         f'<rect width="{W}" height="{H}" fill="url(#g1)"/>',
         f'<rect width="{W}" height="{H}" fill="url(#g2)"/>']

    st = 'fill="none" stroke="#e6e6e6"'
    # --- turbine / dial at right
    cx, cy = 960, 200
    o.append(f'<g opacity=".9">')
    for r, w, dash in [(170, .6, "2 6"), (150, 1, ""), (128, .6, "1 3"), (104, 1.2, ""), (80, .6, "8 4"), (56, 1, ""), (30, 1.4, ""), (12, 1, "")]:
        d = f' stroke-dasharray="{dash}"' if dash else ""
        o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" {st} stroke-width="{w}"{d}/>')
    # ticks ring (rotating)
    o.append(f'<g><animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="60s" repeatCount="indefinite"/>')
    for i in range(120):
        a = math.radians(i * 3)
        r1, r2 = 150, (140 if i % 5 else 132)
        o.append(f'<line x1="{cx+r1*math.cos(a):.1f}" y1="{cy+r1*math.sin(a):.1f}" x2="{cx+r2*math.cos(a):.1f}" y2="{cy+r2*math.sin(a):.1f}" stroke="#bdbdbd" stroke-width=".8"/>')
    for i in range(0, 360, 30):
        a = math.radians(i)
        o.append(f'<text x="{cx+160*math.cos(a):.1f}" y="{cy+160*math.sin(a)+3:.1f}" fill="#777" font-size="9" font-family="{MONO}" text-anchor="middle">{i:03d}</text>')
    o.append('</g>')
    # turbine blades (counter-rotating)
    o.append(f'<g><animateTransform attributeName="transform" type="rotate" from="360 {cx} {cy}" to="0 {cx} {cy}" dur="24s" repeatCount="indefinite"/>')
    for i in range(18):
        a = math.radians(i * 20)
        b = a + math.radians(26)
        x1, y1 = cx + 32 * math.cos(a), cy + 32 * math.sin(a)
        x2, y2 = cx + 102 * math.cos(b), cy + 102 * math.sin(b)
        qx, qy = cx + 80 * math.cos(a), cy + 80 * math.sin(a)
        o.append(f'<path d="M{x1:.1f} {y1:.1f}Q{qx:.1f} {qy:.1f} {x2:.1f} {y2:.1f}" {st} stroke-width=".9" opacity=".8"/>')
    o.append('</g>')
    # crosshair + dimension lines
    o.append(f'<path d="M{cx-190} {cy}H{cx+190}M{cx} {cy-190}V{cy+190}" stroke="#555" stroke-width=".6" stroke-dasharray="10 4 2 4"/>')
    o.append(f'<path d="M{cx-150} 375H{cx+150}M{cx-150} 368V382M{cx+150} 368V382" stroke="#888" stroke-width=".8"/>')
    o.append(f'<text x="{cx}" y="370" fill="#888" font-size="10" font-family="{MONO}" text-anchor="middle">Ø 300.00</text>')
    o.append('</g>')

    # --- gear on far left top (small)
    gx, gy, R, teeth = 70, 330, 46, 14
    pts = []
    for i in range(teeth * 4):
        a = 2 * math.pi * i / (teeth * 4)
        r = R if (i % 4) in (1, 2) else R - 8
        pts.append(f"{gx+r*math.cos(a):.1f},{gy+r*math.sin(a):.1f}")
    o.append(f'<g opacity=".55"><animateTransform attributeName="transform" type="rotate" from="0 {gx} {gy}" to="360 {gx} {gy}" dur="30s" repeatCount="indefinite"/>'
             f'<polygon points="{" ".join(pts)}" {st} stroke-width=".9"/><circle cx="{gx}" cy="{gy}" r="14" {st}/><circle cx="{gx}" cy="{gy}" r="26" {st} stroke-dasharray="2 3"/></g>')

    # --- scattered formulas
    formulas = [(560, 40, "∮ E·dl = −dΦ/dt"), (720, 372, "f(x) = Σ aₙ·cos(nωx)"), (40, 32, "λ = h / p"),
                (630, 330, "∇·B = 0"), (420, 380, "O(n log n)"), (1110, 30, "e^{iπ} + 1 = 0"), (1090, 385, "P ≟ NP"),
                (210, 376, "∫ f(x) dx")]
    for x, y, t in formulas:
        o.append(f'<text x="{x}" y="{y}" fill="#5a5a5a" font-size="12" font-family="{MONO}" font-style="italic">{esc(t)}</text>')
    # sine wave
    path = "M560 300" + "".join(f"L{560+i*2} {300-14*math.sin(i/6):.1f}" for i in range(1, 90))
    o.append(f'<path d="{path}" fill="none" stroke="#666" stroke-width=".8"/>')

    # --- periodic table tiles  K I V I
    tiles = [("19", "K", "Potassium", "39.098"), ("53", "I", "Iodine", "126.90"),
             ("23", "V", "Vanadium", "50.942"), ("53", "I", "Iodine", "126.90")]
    tx, ty, ts = 70, 78, 108
    for i, (n, sym, name, mass) in enumerate(tiles):
        x = tx + i * (ts + 10)
        fill = "#f2f2f2" if i % 2 == 0 else "#070707"
        fg = "#070707" if i % 2 == 0 else "#f2f2f2"
        o.append(f'<g><rect x="{x}" y="{ty}" width="{ts}" height="{ts}" fill="{fill}" stroke="#f2f2f2" stroke-width="2"/>'
                 f'<text x="{x+9}" y="{ty+20}" fill="{fg}" font-size="14" font-family="{MONO}">{n}</text>'
                 f'<text x="{x+ts-9}" y="{ty+20}" fill="{fg}" font-size="10" font-family="{MONO}" text-anchor="end">{mass}</text>'
                 f'<text x="{x+ts/2}" y="{ty+74}" fill="{fg}" font-size="54" font-weight="700" font-family="{MONO}" text-anchor="middle">{sym}</text>'
                 f'<text x="{x+ts/2}" y="{ty+97}" fill="{fg}" font-size="11" font-family="{MONO}" text-anchor="middle">{name}</text></g>')
    o.append(f'<text x="{tx}" y="{ty+ts+38}" fill="#f2f2f2" font-size="22" font-family="{MONO}" letter-spacing="2">AI SOLUTIONS &amp; CLOUD ENGINEER</text>')
    o.append(f'<text x="{tx}" y="{ty+ts+64}" fill="#8a8a8a" font-size="14" font-family="{MONO}">aws · serverless · genai · devops · homelab</text>')
    # blinking cursor
    o.append(f'<rect x="{tx}" y="{ty+ts+80}" width="11" height="18" fill="#f2f2f2"><animate attributeName="opacity" values="1;0" keyTimes="0;.5" calcMode="discrete" dur="1.1s" repeatCount="indefinite"/></rect>')
    o.append(f'<text x="{tx+20}" y="{ty+ts+95}" fill="#5a5a5a" font-size="12" font-family="{MONO}">kivi@kivipi:~$</text>')
    # title block (blueprint stamp)
    o.append(f'<g font-family="{MONO}" font-size="9" fill="#777"><rect x="586" y="58" width="180" height="58" fill="none" stroke="#444"/>'
             '<path d="M586 77H766M586 96H766M676 77V116" stroke="#444"/>'
             '<text x="594" y="71">DWG: KIVI-268 / README</text><text x="594" y="90">SCALE 1:1</text><text x="684" y="90">REV. 2026</text>'
             '<text x="594" y="109">SHEET 01/01</text><text x="684" y="109">© KiVi268</text></g>')
    o.append(f'<rect width="{W}" height="{H}" fill="url(#vig)"/>')
    o.append(f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" fill="none" stroke="#2a2a2a"/>')
    o.append('</svg>')
    open(f"{OUT}/banner.svg", "w").write("\n".join(o))


# ---------------------------------------------------------------- pixel avatar
def avatar(grid_only=False):
    N = 32
    g = [["." for _ in range(N)] for _ in range(N)]

    def rect(x, y, w, h, c):
        for j in range(y, y + h):
            for i in range(x, x + w):
                g[j][i] = c

    def px(x, y, c):
        g[y][x] = c

    # legs (crossed), drawn first so the laptop sits on top
    rect(3, 25, 26, 3, "1"); rect(4, 25, 24, 1, "2"); rect(3, 28, 5, 1, "2"); rect(24, 28, 5, 1, "2")
    rect(14, 26, 4, 2, "2")
    # hoodie
    rect(10, 11, 12, 1, "4"); rect(8, 12, 16, 1, "4"); rect(7, 13, 18, 1, "4"); rect(6, 14, 20, 10, "4")
    rect(5, 16, 2, 8, "3"); rect(25, 16, 2, 8, "3")
    for y in (12, 13, 14):
        px(14, y, "6"); px(17, y, "6")
    rect(12, 11, 8, 1, "3")
    # head
    rect(11, 6, 10, 4, "6"); rect(12, 6, 8, 1, "5"); rect(12, 10, 8, 1, "5")
    rect(11, 6, 1, 3, "5"); rect(20, 6, 1, 3, "5")
    # cap
    rect(12, 2, 8, 1, "2"); rect(11, 3, 10, 1, "2"); rect(10, 4, 12, 1, "2"); px(13, 3, "3"); px(12, 4, "3")
    rect(9, 5, 15, 1, "1")
    # laptop lid (back side) + logo
    rect(8, 16, 16, 9, "2"); rect(9, 17, 14, 7, "3")
    # base + hands
    rect(6, 24, 20, 1, "5"); rect(7, 25, 18, 1, "4")
    rect(5, 23, 3, 2, "6"); rect(24, 23, 3, 2, "6")
    # floor shadow
    rect(5, 29, 22, 1, "5")

    if grid_only:
        return g
    pal = {"1": "#0f0f0f", "2": "#262626", "3": "#444", "4": "#6b6b6b", "5": "#9c9c9c", "6": "#cfcfcf", "7": "#fff"}
    S = 10
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{N*S}" height="{N*S}" viewBox="0 0 {N*S} {N*S}" shape-rendering="crispEdges">',
         '<defs><pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity=".06"/></pattern></defs>',
         f'<rect width="{N*S}" height="{N*S}" fill="#cdcdcd"/>']
    for y in range(N):
        x = 0
        while x < N:
            c = g[y][x]
            if c == ".":
                x += 1; continue
            x0 = x
            while x < N and g[y][x] == c:
                x += 1
            o.append(f'<rect x="{x0*S}" y="{y*S}" width="{(x-x0)*S}" height="{S}" fill="{pal[c]}"/>')
    # ">_" on the lid with blinking underscore
    for (x, y) in [(13, 18), (14, 19), (15, 20), (14, 21), (13, 22)]:
        o.append(f'<rect x="{x*S}" y="{y*S}" width="{S}" height="{S}" fill="#e8e8e8"/>')
    o.append(f'<rect x="{16*S}" y="{22*S}" width="{3*S}" height="{S}" fill="#e8e8e8"><animate attributeName="opacity" values="1;0" keyTimes="0;.5" calcMode="discrete" dur="1.1s" repeatCount="indefinite"/></rect>')
    o.append(f'<rect width="{N*S}" height="{N*S}" fill="url(#scan)"/>')
    o.append('</svg>')
    open(f"{OUT}/avatar.svg", "w").write("\n".join(o))


# ---------------------------------------------------------------- ascii poster
def donut_frame(A, B, cols=66, rows=32):
    chars = " .:^~!7?JY5PG#&B@"
    out = [[" "] * cols for _ in range(rows)]
    z = [[0.0] * cols for _ in range(rows)]
    cA, sA, cB, sB = math.cos(A), math.sin(A), math.cos(B), math.sin(B)
    t = 0.0
    while t < 2 * math.pi:
        ct, st_ = math.cos(t), math.sin(t)
        p = 0.0
        while p < 2 * math.pi:
            cp, sp = math.cos(p), math.sin(p)
            h = ct + 2
            D = 1 / (sp * h * sA + st_ * cA + 5)
            tt = sp * h * cA - st_ * sA
            x = int(cols / 2 + 52 * D * (cp * h * cB - tt * sB))
            y = int(rows / 2 + 28 * D * (cp * h * sB + tt * cB))
            L = ((st_ * sA - sp * ct * cA) * cB - sp * ct * sA - st_ * cA - cp * ct * sB)
            if 0 <= y < rows and 0 <= x < cols and D > z[y][x]:
                z[y][x] = D
                n = max(0, int(L * 8))
                out[y][x] = chars[min(len(chars) - 1, n + 1)]
            p += 0.035
        t += 0.09
    return ["".join(r) for r in out]


def poster():
    W, H = 1200, 520
    F = 36
    CW, LH, FS = 8.4, 14, 14
    ox, oy = 590, 50
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
         f'<rect width="{W}" height="{H}" fill="#1c1c1c"/>',
         f'<g font-family="{MONO}" font-size="{FS}" fill="#ededed" xml:space="preserve">']
    T = 4.8
    for f in range(F):
        A = 1.0 + f * 2 * math.pi / F
        B = 0.5 + f * 2 * math.pi / F * 0.5
        lines = donut_frame(A, B)
        a, b = f / F, (f + 1) / F
        if f == 0:
            vals, kt = "1;0", f"0;{b:.4f}"
        else:
            vals, kt = "0;1;0", f"0;{a:.4f};{b:.4f}"
        o.append(f'<g opacity="{1 if f == 0 else 0}"><animate attributeName="opacity" values="{vals}" keyTimes="{kt}" calcMode="discrete" dur="{T}s" repeatCount="indefinite"/>')
        for i, ln in enumerate(lines):
            for m in re.finditer(r"\S+", ln):
                run = m.group()
                o.append(f'<text x="{ox+m.start()*CW:.1f}" y="{oy+i*LH}" textLength="{len(run)*CW:.1f}" lengthAdjust="spacingAndGlyphs">{esc(run)}</text>')
        o.append('</g>')
    o.append('</g>')
    # left typography, poster style
    o.append(f'<g font-family="Helvetica,Arial,sans-serif" fill="#f5f5f5">'
             f'<text x="70" y="150" font-size="13" font-weight="700" letter-spacing="1">SEEK</text>'
             f'<text x="70" y="270" font-size="40" font-weight="800" letter-spacing="-1">SYSTEM ECSTASY</text>'
             f'<text x="70" y="306" font-size="13" font-weight="700" letter-spacing="1">THE CONCEPT OF KIVI</text></g>')
    body = ["Kivi (noun): the quiet rush of finally understanding",
            "how a system works — from the packet on the wire to the",
            "lambda in the cloud. Triggered by green pipelines, a",
            "homelab that survives the night and a protocol that",
            "keeps its secrets. Rare, addictive, and only reached",
            "through hard work and dedication to the craft."]
    for i, ln in enumerate(body):
        o.append(f'<text x="70" y="{340+i*20}" font-family="Helvetica,Arial,sans-serif" font-size="14" fill="#cfcfcf">{esc(ln)}</text>')
    o.append(f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" fill="none" stroke="#2e2e2e"/></svg>')
    open(f"{OUT}/kivi-concept.svg", "w").write("\n".join(o))



if __name__ == "__main__":
    OUT = sys.argv[1]
    os.makedirs(OUT, exist_ok=True)
    banner(); avatar(); poster()
    for f in sorted(os.listdir(OUT)):
        print(f, os.path.getsize(f"{OUT}/{f}"))

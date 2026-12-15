#!/usr/bin/env python3
"""Monochrome profile v3: status bar, space hero, neofetch, code-glitch figure,
tmux stack grid, btop monitor and cava divider. Pure SVG, no external services.

usage: python3 scripts/gen_v3.py assets
Icons in scripts/icons come from Simple Icons (CC0)."""
import math, os, random, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_assets  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets"
os.makedirs(OUT, exist_ok=True)
MONO = "'JetBrains Mono','Fira Code',Consolas,Menlo,'DejaVu Sans Mono',monospace"
SANS = "Helvetica,Arial,sans-serif"
BG, PANEL, LINE, TXT, DIM, HI = "#0a0a0a", "#0e0e0e", "#2b2b2b", "#d6d6d6", "#6e6e6e", "#ffffff"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg(w, h, body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<defs>{defs}</defs>' + "".join(body) + '</svg>')


def save(name, data):
    open(f"{OUT}/{name}", "w").write(data)


def text(x, y, t, size=12, fill=TXT, anchor="start", weight="400", font=MONO, ls="0", extra=""):
    return (f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-family="{font}" text-anchor="{anchor}" '
            f'font-weight="{weight}" letter-spacing="{ls}" {extra}>{esc(t)}</text>')


def blink(dur="1.1s"):
    return f'<animate attributeName="opacity" values="1;0" keyTimes="0;.5" calcMode="discrete" dur="{dur}" repeatCount="indefinite"/>'


def cycle(i, n, total):
    """discrete opacity animation: item i of n visible for total/n seconds."""
    a, b = i / n, (i + 1) / n
    if i == 0:
        return f'<animate attributeName="opacity" values="1;0" keyTimes="0;{b:.4f}" calcMode="discrete" dur="{total}s" repeatCount="indefinite"/>'
    return f'<animate attributeName="opacity" values="0;1;0" keyTimes="0;{a:.4f};{b:.4f}" calcMode="discrete" dur="{total}s" repeatCount="indefinite"/>'


def window(x, y, w, h, title, body_fill=PANEL):
    """terminal window chrome (monochrome dots)."""
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{body_fill}" stroke="{LINE}"/>',
         f'<path d="M{x} {y+34}H{x+w}" stroke="{LINE}"/>']
    for i, c in enumerate(["#e6e6e6", "#8a8a8a", "#3a3a3a"]):
        o.append(f'<circle cx="{x+20+i*18}" cy="{y+17}" r="5.5" fill="{c}"/>')
    o.append(text(x + w / 2, y + 22, title, 12, DIM, "middle"))
    return o


# ------------------------------------------------------------------ status bar
def statusbar():
    W, H = 1200, 46
    o = [f'<rect width="{W}" height="{H}" fill="{BG}"/>']

    def pill(x, w):
        o.append(f'<rect x="{x}" y="8" width="{w}" height="30" rx="8" fill="#111" stroke="{LINE}"/>')

    pill(10, 236)
    for i, ws in enumerate(["I", "II", "III", "IV", "V"]):
        x = 26 + i * 44
        if i == 1:
            o.append(f'<rect x="{x-6}" y="13" width="40" height="20" rx="5" fill="{HI}"/>')
            o.append(text(x + 14, 28, ws, 12, BG, "middle", "700"))
        else:
            o.append(text(x + 14, 28, ws, 12, DIM, "middle"))
    pill(392, 416)
    o.append(text(600, 28, "kivi: ~/profile — nvim README.md", 12, TXT, "middle"))

    pill(882, 308)
    # cpu sparkline (animated)
    o.append(text(898, 28, "cpu", 11, DIM))
    for i in range(8):
        hs = [4, 9, 6, 14, 8, 11, 5, 13, 7]
        vals = ";".join(str(hs[(i + k) % len(hs)]) for k in range(len(hs)))
        ys = ";".join(str(32 - hs[(i + k) % len(hs)]) for k in range(len(hs)))
        o.append(f'<rect x="{926+i*5}" width="3" fill="{TXT}"><animate attributeName="height" values="{vals}" dur="2.4s" repeatCount="indefinite"/>'
                 f'<animate attributeName="y" values="{ys}" dur="2.4s" repeatCount="indefinite"/></rect>')
    o.append(text(980, 28, "mem 3.1G", 11, TXT))
    o.append(text(1050, 28, "♪ lo-fi", 11, TXT))
    o.append(text(1110, 28, "◐ 47°C", 11, TXT))
    o.append(f'<circle cx="1176" cy="23" r="3" fill="{HI}">{blink("2s")}</circle>')
    save("statusbar.svg", svg(W, H, o))


# ------------------------------------------------------------------ space hero
def hero():
    W, H = 1200, 600
    rnd = random.Random(268)
    defs = ['<radialGradient id="glow" cx="50%" cy="40%" r="60%"><stop offset="0" stop-color="#1a1a1a"/><stop offset="1" stop-color="#050505"/></radialGradient>',
            '<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#050505" stop-opacity="0"/><stop offset="1" stop-color="#050505"/></linearGradient>',
            '<clipPath id="sky"><rect width="1200" height="440"/></clipPath>']
    o = [f'<rect width="{W}" height="{H}" fill="url(#glow)"/>']
    # stars
    for i in range(260):
        x, y = rnd.uniform(0, W), rnd.uniform(0, 430)
        r = rnd.choice([.5, .6, .7, .9, 1.1, 1.4])
        op = rnd.uniform(.3, 1)
        tw = ""
        if rnd.random() < .18:
            d = rnd.uniform(2, 6)
            tw = f'<animate attributeName="opacity" values="{op:.2f};.1;{op:.2f}" dur="{d:.1f}s" begin="{rnd.uniform(0, 5):.1f}s" repeatCount="indefinite"/>'
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#fff" opacity="{op:.2f}">{tw}</circle>')
    # sparkle stars
    for (x, y, s) in [(170, 90, 7), (1010, 380, 6), (560, 60, 5), (880, 70, 6)]:
        o.append(f'<path d="M{x} {y-s}L{x+1} {y-1}L{x+s} {y}L{x+1} {y+1}L{x} {y+s}L{x-1} {y+1}L{x-s} {y}L{x-1} {y-1}Z" fill="#fff">'
                 f'<animate attributeName="opacity" values="1;.3;1" dur="3s" begin="{rnd.uniform(0,3):.1f}s" repeatCount="indefinite"/></path>')

    def banded(cx, cy, r, n, tilt=0, cid="p"):
        defs.append(f'<clipPath id="{cid}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>')
        g = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#0c0c0c"/>', f'<g clip-path="url(#{cid})"><g transform="rotate({tilt} {cx} {cy})">']
        for k in range(n):
            y = cy - r + (k + .5) * 2 * r / n
            amp = rnd.uniform(1, 4)
            pts = " ".join(f"{cx - r + j * 2 * r / 24:.1f},{y + amp * math.sin(j / 2 + k):.1f}" for j in range(25))
            g.append(f'<polyline points="{pts}" fill="none" stroke="#e8e8e8" stroke-width="{rnd.choice([.6, .8, 1.2, 1.8])}" opacity="{rnd.uniform(.35, .9):.2f}"/>')
        g.append('</g></g>')
        g.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#f2f2f2" stroke-width="1.6"/>')
        # terminator shadow
        defs.append(f'<radialGradient id="{cid}s" cx="35%" cy="30%" r="80%"><stop offset=".45" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".8"/></radialGradient>')
        g.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{cid}s)"/>')
        return g

    # ringed planet (back ring, planet, front ring)
    pcx, pcy, pr = 930, 150, 70
    ring = lambda half: (f'<g transform="rotate(-18 {pcx} {pcy})">' +
                         "".join(f'<path d="M{pcx-rr} {pcy} A{rr} {rr*.26} 0 0 {half} {pcx+rr} {pcy}" fill="none" stroke="#f0f0f0" stroke-width="{sw}" opacity="{op}"/>'
                                 for rr, sw, op in [(150, 1.6, 1), (138, 4, .55), (126, 1, .9), (112, 2.5, .35)]) + '</g>')
    o.append(ring(0))
    o += banded(pcx, pcy, pr, 14, -18, "pA")
    o.append(ring(1).replace("</g>", "") + "</g>")
    # gas giant left
    o += banded(250, 140, 58, 16, 8, "pB")
    # moons
    o += banded(330, 70, 16, 6, 0, "pC")
    o.append(f'<circle cx="215" cy="215" r="22" fill="#0c0c0c" stroke="#f2f2f2" stroke-width="1.4"/>')
    for k in range(4):
        o.append(f'<path d="M{199+k*2} {206+k*6}H{231-k*2}" stroke="#ddd" stroke-width=".8" opacity=".7"/>')
    o.append(f'<circle cx="760" cy="120" r="9" fill="#0c0c0c" stroke="#eee" stroke-width="1.2"/>')
    o.append(f'<circle cx="80" cy="300" r="5" fill="#fff" opacity=".9"/>')
    # orbit trace
    o.append(f'<ellipse cx="600" cy="230" rx="560" ry="130" fill="none" stroke="#fff" stroke-width=".5" stroke-dasharray="2 9" opacity=".25" transform="rotate(-6 600 230)"/>')
    # shooting star
    o.append('<g opacity="0"><line x1="0" y1="0" x2="-120" y2="-40" stroke="#fff" stroke-width="1.4" stroke-linecap="round"/>'
             '<animateTransform attributeName="transform" type="translate" values="420 40;760 160" dur="1.2s" begin="2s;shoot.end+7s" id="shoot" fill="freeze"/>'
             '<animate attributeName="opacity" values="0;1;0" dur="1.2s" begin="2s;shoot.end+7s"/></g>')

    # water
    hy = 440
    o.append(f'<rect y="{hy}" width="{W}" height="{H-hy}" fill="#060606"/>')
    o.append(f'<path d="M0 {hy}H{W}" stroke="#2a2a2a"/>')
    fx, fy = 600, 488
    # static ripples
    for k in range(1, 26):
        rx, ry = 40 + k * 26, 8 + k * 4.6
        dash = f"{rnd.randint(30, 140)} {rnd.randint(4, 30)}"
        o.append(f'<ellipse cx="{fx}" cy="{fy}" rx="{rx}" ry="{ry}" fill="none" stroke="#fff" stroke-width="{max(.4, 1.4 - k * .04):.2f}" '
                 f'stroke-dasharray="{dash}" stroke-dashoffset="{rnd.randint(0, 200)}" opacity="{max(.12, .85 - k * .03):.2f}" clip-path="url(#water)"/>')
    defs.append(f'<clipPath id="water"><rect y="{hy}" width="{W}" height="{H-hy}"/></clipPath>')
    # expanding ripples
    for k in range(3):
        o.append(f'<ellipse cx="{fx}" cy="{fy}" rx="40" ry="8" fill="none" stroke="#fff" stroke-width="1.2" clip-path="url(#water)">'
                 f'<animate attributeName="rx" values="40;700" dur="6s" begin="{k*2}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="ry" values="8;125" dur="6s" begin="{k*2}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values=".9;0" dur="6s" begin="{k*2}s" repeatCount="indefinite"/></ellipse>')
    # planet reflection
    for k in range(9):
        w = rnd.randint(20, 90)
        o.append(f'<path d="M{pcx - w/2 + rnd.randint(-20, 20)} {hy + 14 + k*11}h{w}" stroke="#fff" stroke-width="1" opacity="{.35 - k*.03:.2f}"/>')
    # figure (hooded, from behind) waist-deep
    fig = ("M600 330 C 636 330 652 358 654 392 C 655 410 650 424 643 434 "
           "C 676 442 704 456 714 486 L 716 500 L 484 500 L 486 486 C 496 456 524 442 557 434 "
           "C 550 424 545 410 546 392 C 548 358 564 330 600 330 Z")
    o.append(f'<path d="{fig}" fill="#070707" stroke="#f2f2f2" stroke-width="1.6"/>')
    o.append('<path d="M600 336 C 600 380 600 410 600 432" stroke="#3a3a3a" stroke-width="1"/>')  # hood seam
    o.append(f'<rect x="470" y="{fy-2}" width="260" height="30" fill="#060606"/>')
    o.append(f'<ellipse cx="{fx}" cy="{fy}" rx="128" ry="13" fill="none" stroke="#fff" stroke-width="1.4" opacity=".9"/>')
    # captions
    o.append(f'<rect y="{H-70}" width="{W}" height="70" fill="url(#fade)"/>')
    o.append(text(40, H - 28, "kivi:~$ look up", 13, "#9a9a9a"))
    o.append(f'<rect x="172" y="{H-41}" width="9" height="16" fill="#e6e6e6">{blink()}</rect>')
    o.append(text(W - 40, H - 28, "K  I  V  I   ·   AI SOLUTIONS & CLOUD ENGINEER", 13, "#e6e6e6", "end", ls="1"))
    save("hero.svg", svg(W, H, o, "".join(defs)))


# ------------------------------------------------------------------ neofetch
def neofetch():
    W, H = 1200, 470
    o = window(10, 10, W - 20, H - 20, "kivi: ~ — neofetch")
    g = gen_assets.avatar(grid_only=True)
    pal = {"1": "#151515", "2": "#2e2e2e", "3": "#4c4c4c", "4": "#737373", "5": "#a3a3a3", "6": "#d4d4d4"}
    S, ox, oy = 10, 60, 74
    o.append(f'<rect x="{ox-10}" y="{oy-10}" width="{32*S+20}" height="{32*S+20}" fill="#cdcdcd" rx="4"/>')
    for y in range(32):
        x = 0
        while x < 32:
            c = g[y][x]
            if c == ".":
                x += 1; continue
            x0 = x
            while x < 32 and g[y][x] == c:
                x += 1
            o.append(f'<rect x="{ox+x0*S}" y="{oy+y*S}" width="{(x-x0)*S}" height="{S}" fill="{pal[c]}" shape-rendering="crispEdges"/>')
    for (x, y) in [(13, 18), (14, 19), (15, 20), (14, 21), (13, 22)]:
        o.append(f'<rect x="{ox+x*S}" y="{oy+y*S}" width="{S}" height="{S}" fill="#efefef"/>')
    o.append(f'<rect x="{ox+16*S}" y="{oy+22*S}" width="{3*S}" height="{S}" fill="#efefef">{blink()}</rect>')

    lx, vx, y0, lh = 450, 560, 82, 25
    rows = [("", "kivi"), ("", "─" * 28),
            ("role", "AI Solutions & Cloud Engineer"),
            ("os", "Linux"),
            ("host", "self-hosted homelab"),
            ("cloud", "AWS serverless — Lambda · API GW · DynamoDB"),
            ("ai", "Claude · MCP · Copilot · Spec Kit"),
            ("shell", "bash · python · java"),
            ("homelab", "Docker · containers · VPN"),
            ("focus", "clean code · system understanding"),
            ("quest", "shipping an end-to-end encrypted messenger"),
            ("uptime", "coding since 2022")]
    for i, (k, v) in enumerate(rows):
        y = y0 + i * lh
        line = []
        if k:
            line.append(text(lx, y, k, 14, HI, weight="700"))
            line.append(text(vx, y, v, 14, "#bdbdbd"))
        else:
            line.append(text(lx, y, v, 15 if i == 0 else 14, HI if i == 0 else "#444", weight="700" if i == 0 else "400"))
        o.append(f'<g opacity="0"><set attributeName="opacity" to="1" begin="{.25 + i*.12:.2f}s" fill="freeze"/>{"".join(line)}</g>')
    # palette
    grays = ["#0a0a0a", "#262626", "#404040", "#595959", "#737373", "#8c8c8c", "#a6a6a6", "#c0c0c0", "#d9d9d9", "#f2f2f2", "#ffffff"]
    py = y0 + len(rows) * lh - 2
    for i, c in enumerate(grays[1:]):
        o.append(f'<rect x="{lx + i*34}" y="{py}" width="30" height="16" fill="{c}"/>')
    # prompt
    o.append(text(lx, H - 40, "kivi:~$", 14, "#9a9a9a"))
    o.append(f'<rect x="{lx+70}" y="{H-54}" width="9" height="17" fill="#e6e6e6">{blink()}</rect>')
    save("neofetch.svg", svg(W, H, o))


# ------------------------------------------------------------------ code glitch + fortune
CODE = """#!/usr/bin/env bash
set -euo pipefail
for svc in $(docker compose ps --services); do docker compose restart "$svc"; done
aws lambda invoke --function-name handler --payload file://event.json out.json
public record Message(UUID id, byte[] ciphertext, Instant sentAt) {}
@RestController class Health { @GetMapping("/healthz") String ok() { return "ok"; } }
def handler(event, context): return {"statusCode": 200, "body": json.dumps(event)}
while true; do git pull --rebase && ./gradlew test && break; sleep 5; done
SELECT date_trunc('day', created_at) AS d, count(*) FROM events GROUP BY d ORDER BY d;
kubectl rollout status deploy/api --timeout=120s
fn main() { let msg = "hello, world"; println!("{msg}"); }
resources: { Function: { Type: AWS::Serverless::Function, Properties: { Runtime: java21 } } }
mcp.tool("search_docs", lambda q: index.query(q, top_k=5))
val state = remember { mutableStateOf(emptyList<Chat>()) }
try { return repo.findById(id).orElseThrow(); } catch (Exception e) { log.warn(e.getMessage()); }
python -m pytest -q && echo "green" || echo "red"
cat /etc/os-release | head -n 2; uname -srm; free -h
""".strip().splitlines()


def glitch():
    W, H = 1200, 640
    rnd = random.Random(7)
    lh, fs = 13, 11
    nlines = H // lh + 1
    lines = []
    for i in range(nlines):
        s = ""
        while len(s) < 200:
            s += rnd.choice(CODE) + "   "
        start = rnd.randint(0, 40)
        lines.append(s[start:start + 190])
    tl = "".join(f'<text x="-10" y="{(i+1)*lh}" textLength="1220" lengthAdjust="spacingAndGlyphs" xml:space="preserve">{esc(l)}</text>' for i, l in enumerate(lines))
    # hooded bust silhouette (right side) with face void and drawstrings (evenodd holes)
    fig = ("M820 70 C 930 70 1000 150 1004 262 C 1006 330 990 372 968 404 "
           "C 1060 430 1140 480 1172 640 L 468 640 C 500 480 580 430 672 404 "
           "C 650 372 634 330 636 262 C 640 150 710 70 820 70 Z "
           "M726 268 A94 124 0 1 0 914 268 A94 124 0 1 0 726 268 Z "
           "M792 410 h8 v120 h-8 Z M840 410 h8 v120 h-8 Z")
    defs = [f'<clipPath id="fig"><path d="{fig}" clip-rule="evenodd"/></clipPath>',
            '<linearGradient id="lit" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".55" stop-color="#bdbdbd"/><stop offset="1" stop-color="#4a4a4a"/></linearGradient>',
            f'<g id="dimcode" font-family="{MONO}" font-size="{fs}" fill="#1b1b1b">{tl}</g>',
            f'<g id="hicode" font-family="{MONO}" font-size="{fs}" fill="url(#lit)" font-weight="700">{tl}</g>']
    o = [f'<rect width="{W}" height="{H}" fill="#050505"/>', '<use href="#dimcode" xlink:href="#dimcode"/>',
         '<g clip-path="url(#fig)"><use href="#hicode" xlink:href="#hicode"/></g>',
         f'<path d="{fig}" fill="none" stroke="#fff" stroke-width="1.2" opacity=".55"/>']
    # glitch slices
    for k in range(7):
        y = rnd.randint(90, 600)
        h = rnd.choice([6, 9, 13, 18])
        defs.append(f'<clipPath id="band{k}"><rect x="0" y="{y}" width="{W}" height="{h}"/></clipPath>')
        dx = rnd.choice([-28, -16, 14, 22, 34])
        t0 = rnd.uniform(.05, .85)
        vals = f"0 0;{dx} 0;{-dx//3} 0;0 0"
        kt = f"0;{t0:.3f};{t0+.03:.3f};{t0+.06:.3f}"
        o.append(f'<g clip-path="url(#band{k})"><rect x="0" y="{y}" width="{W}" height="{h}" fill="#050505" opacity="0">'
                 f'<animate attributeName="opacity" values="0;1;0;0" keyTimes="{kt}" calcMode="discrete" dur="{rnd.uniform(3,6):.1f}s" repeatCount="indefinite"/></rect>'
                 f'<g><animateTransform attributeName="transform" type="translate" values="{vals}" keyTimes="{kt}" calcMode="discrete" dur="{rnd.uniform(3,6):.1f}s" repeatCount="indefinite"/>'
                 f'<g clip-path="url(#fig)"><use href="#hicode" xlink:href="#hicode"/></g></g></g>')
    # scanline
    o.append(f'<rect x="0" y="0" width="{W}" height="2" fill="#fff" opacity=".12"><animate attributeName="y" values="0;{H}" dur="5s" repeatCount="indefinite"/></rect>')
    # fortune box
    bx, by, bw, bh = 48, 300, 470, 220
    o.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="#050505" fill-opacity=".92" stroke="#3a3a3a"/>')
    o.append(text(bx + 22, by + 34, "kivi:~$ fortune", 13, "#9a9a9a"))
    quotes = [("I didn't expect anything,", "and so I was amazed by everything.", "Anton Chekhov")]
    for i, (a, b, who) in enumerate(quotes):
        anim = cycle(i, len(quotes), 30) if len(quotes) > 1 else ""
        o.append(f'<g opacity="{1 if i == 0 else 0}">{anim}'
                 + text(bx + 22, by + 92, "“" + a, 20, HI, font=SANS, weight="700")
                 + text(bx + 22, by + 122, b + "”", 20, HI, font=SANS, weight="700")
                 + text(bx + 22, by + 170, "— " + who, 13, "#9a9a9a") + '</g>')
    o.append(f'<rect x="{bx+22}" y="{by+190}" width="9" height="15" fill="#e6e6e6">{blink()}</rect>')
    # title
    o.append(text(48, 110, "SEEK THE SYSTEM", 13, "#e6e6e6", font=SANS, weight="700", ls="3"))
    o.append(text(48, 170, "BEHIND THE CODE", 44, HI, font=SANS, weight="800", ls="-1"))
    o.append(text(48, 204, "every line is a decision · every decision is a trade-off", 12, "#8a8a8a"))
    save("glitch.svg", svg(W, H, o, "".join(defs)))


# ------------------------------------------------------------------ tmux stack grid
def icon(slug):
    s = open(f"{HERE}/icons/{slug}.svg").read()
    return re.search(r'<path d="([^"]+)"', s).group(1)


def stack():
    W, H = 1200, 500
    o = window(10, 10, W - 20, H - 20, "tmux · kivi:stack")
    groups = [("~/cloud", [("λ", "Lambda"), ("API", "API GW"), ("DDB", "DynamoDB"), ("ID", "Cognito"), ("EB", "EventBridge"), ("SQS", "SQS")]),
              ("~/ops", [("docker", "Docker"), ("kubernetes", "K8s"), ("gitlab", "GitLab CI"), ("linux", "Linux"), ("ubuntu", "Ubuntu"), ("git", "Git")]),
              ("~/code", [("openjdk", "Java"), ("springboot", "Spring"), ("kotlin", "Kotlin"), ("rust", "Rust"), ("python", "Python"), ("gnubash", "Bash")]),
              ("~/ai+data", [("claude", "Claude"), ("modelcontextprotocol", "MCP"), ("githubcopilot", "Copilot"), ("github", "Spec Kit"), ("postgresql", "Postgres"), ("openapiinitiative", "OpenAPI")])]
    pw, ph = 560, 178
    n = 0
    for gi, (name, items) in enumerate(groups):
        px = 30 + (gi % 2) * (pw + 40)
        py = 62 + (gi // 2) * (ph + 18)
        o.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="none" stroke="{LINE}"/>')
        o.append(f'<rect x="{px+14}" y="{py-9}" width="{len(name)*8.6+40:.0f}" height="18" fill="{PANEL}"/>')
        o.append(text(px + 22, py + 5, f"{gi}:{name}", 13, HI, weight="700"))
        for i, (slug, label) in enumerate(items):
            tx, ty = px + 22 + i * 88, py + 32
            o.append(f'<rect x="{tx}" y="{ty}" width="76" height="76" rx="12" fill="#141414" stroke="#2e2e2e">'
                     f'<animate attributeName="stroke" values="#2e2e2e;#ffffff;#2e2e2e" keyTimes="0;.04;.1" dur="9.6s" begin="{n*.4:.1f}s" repeatCount="indefinite"/></rect>')
            if os.path.exists(f"{HERE}/icons/{slug}.svg"):
                o.append(f'<g transform="translate({tx+20} {ty+20}) scale(1.5)"><path d="{icon(slug)}" fill="#f0f0f0"/></g>')
            else:
                o.append(text(tx + 38, ty + 47, slug, 24 if len(slug) < 2 else 17, "#f0f0f0", "middle", "700"))
            o.append(text(tx + 38, ty + 98, label, 11, "#9a9a9a", "middle"))
            n += 1
    # tmux status line
    o.append(f'<rect x="10" y="{H-44}" width="{W-20}" height="34" fill="#151515"/>')
    o.append(text(30, H - 22, "[kivi] 0:cloud  1:ops  2:code  3:ai+data*", 12, TXT))
    o.append(text(W - 30, H - 22, "kivi  ·  tmux 3.4", 12, DIM, "end"))
    save("stack.svg", svg(W, H, o))


# ------------------------------------------------------------------ btop monitor
def monitor():
    W, H = 1200, 520
    rnd = random.Random(3)
    o = [f'<rect width="{W}" height="{H}" fill="{BG}"/>']

    def panel(x, y, w, h, title, sub=""):
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="none" stroke="#3a3a3a"/>')
        o.append(f'<rect x="{x+16}" y="{y-8}" width="{len(title)*8+24}" height="16" fill="{BG}"/>')
        o.append(text(x + 28, y + 5, title, 12, HI, weight="700"))
        if sub:
            o.append(f'<rect x="{x+w-len(sub)*7.2-40:.0f}" y="{y-8}" width="{len(sub)*7.2+24:.0f}" height="16" fill="{BG}"/>')
            o.append(text(x + w - 28, y + 5, sub, 11, DIM, "end"))

    # cpu graph: scrolling dot field
    gx, gy, gw, gh = 20, 20, 1160, 190
    panel(gx, gy, gw, gh, "¹cpu", "commits · builds · tea")
    defs = [f'<clipPath id="cg"><rect x="{gx+10}" y="{gy+14}" width="{gw-210}" height="{gh-24}"/></clipPath>']
    cols = 240
    seq = []
    v = .4
    for i in range(cols):
        v = min(.95, max(.05, v + rnd.uniform(-.18, .18)))
        seq.append(v)
    dots = []
    for rep in range(2):
        for i, v in enumerate(seq):
            x = gx + 14 + (rep * cols + i) * 4
            top = gy + gh - 12 - v * (gh - 34)
            bot = gy + gh - 12
            dots.append(f'<path d="M{x+1} {bot}V{top:.0f}"/>')
    o.append(f'<g clip-path="url(#cg)"><g stroke="#d0d0d0" stroke-width="2" stroke-dasharray="2 2"><animateTransform attributeName="transform" type="translate" from="0 0" to="{-cols*4} 0" dur="40s" repeatCount="indefinite"/>{"".join(dots)}</g></g>')
    # cores
    cx0 = gx + gw - 190
    o.append(f'<path d="M{cx0-6} {gy+14}V{gy+gh-10}" stroke="#2a2a2a"/>')
    for i in range(8):
        y = gy + 34 + i * 18
        o.append(text(cx0 + 4, y, f"core{i}", 11, DIM))
        vals = ";".join(str(rnd.randint(10, 90)) for _ in range(6))
        o.append(f'<rect x="{cx0+60}" y="{y-9}" width="80" height="8" fill="#1d1d1d"/>')
        o.append(f'<rect x="{cx0+60}" y="{y-9}" height="8" fill="#e6e6e6"><animate attributeName="width" values="{vals}" dur="{rnd.uniform(4,7):.1f}s" repeatCount="indefinite"/></rect>')

    # processes
    px, py, pw, ph = 20, 232, 700, 268
    panel(px, py, pw, ph, "²proc", "sorted by: focus")
    hdr = [("PID", 0), ("PROGRAM", 70), ("STATE", 380), ("CPU", 480), ("UPTIME", 590)]
    for h_, dx in hdr:
        o.append(text(px + 20 + dx, py + 32, h_, 11, DIM, weight="700"))
    procs = [("e2e-messenger", "running", "2026→"), ("aws-serverless", "running", "daily"),
             ("mcp-tooling", "running", "weekly"), ("homelab", "running", "24/7"),
             ("learning-rust", "running", "nightly"), ("side-projects", "shipping", "finally"),
             ("sleep", "zombie", "—")]
    for i, (name, st, up) in enumerate(procs):
        y = py + 60 + i * 28
        if i == 0:
            o.append(f'<rect x="{px+10}" y="{y-16}" width="{pw-20}" height="22" fill="#e6e6e6"/>')
        c = BG if i == 0 else TXT
        o.append(text(px + 20, y, str(1000 + i * 37), 12, c))
        o.append(text(px + 90, y, name, 12, c, weight="700" if i == 0 else "400"))
        o.append(text(px + 400, y, st, 12, c))
        vals = ";".join(f"{rnd.uniform(.5, 38):.1f}%" for _ in range(1))
        bw = 80
        o.append(f'<rect x="{px+500}" y="{y-9}" width="{bw}" height="8" fill="{"#bdbdbd" if i == 0 else "#1d1d1d"}"/>')
        vals = ";".join(str(rnd.randint(8, 78)) for _ in range(6))
        o.append(f'<rect x="{px+500}" y="{y-9}" height="8" fill="{BG if i == 0 else "#e6e6e6"}"><animate attributeName="width" values="{vals}" dur="{rnd.uniform(3,6):.1f}s" repeatCount="indefinite"/></rect>')
        o.append(text(px + 610, y, up, 12, c))

    # temps
    tx, ty, tw, th = 740, 232, 440, 120
    panel(tx, ty, tw, th, "³sensors")
    for i, (k, v) in enumerate([("brain", "72°C"), ("tea", "91°C"), ("homelab", "47°C")]):
        y = ty + 36 + i * 28
        o.append(text(tx + 22, y, k, 12, TXT))
        o.append(f'<path d="M{tx+150} {y-4}H{tx+tw-90}" stroke="#2a2a2a" stroke-dasharray="2 4"/>')
        o.append(text(tx + tw - 22, y, v, 12, HI, "end", "700"))
    # net
    nx, ny, nw, nh = 740, 372, 440, 128
    panel(nx, ny, nw, nh, "⁴net", "kivi0")
    for j, (lab, base) in enumerate([("↑ shipping", ny + 62), ("↓ learning", ny + 112)]):
        pts = []
        for i in range(60):
            pts.append(f"{nx+130+i*4.8:.1f},{base - rnd.uniform(2, 34):.1f}")
        o.append(text(nx + 22, base - 10, lab, 12, TXT))
        o.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="#e6e6e6" stroke-width="1.2" stroke-dasharray="600" stroke-dashoffset="600">'
                 f'<animate attributeName="stroke-dashoffset" values="600;0;0" keyTimes="0;.6;1" dur="5s" begin="{j*.8}s" repeatCount="indefinite"/></polyline>')
    save("monitor.svg", svg(W, H, o, "".join(defs)))


# ------------------------------------------------------------------ cava
def cava():
    W, H = 1200, 110
    rnd = random.Random(11)
    o = [f'<rect width="{W}" height="{H}" fill="{BG}"/>']
    n, bw, gap = 100, 8, 4
    x0 = (W - n * (bw + gap)) / 2
    for i in range(n):
        env = math.sin(math.pi * i / n) ** .6
        hs = [max(3, int(env * rnd.uniform(.15, 1) * (H - 14))) for _ in range(7)]
        hs.append(hs[0])
        vals = ";".join(map(str, hs))
        ys = ";".join(str(H - 4 - h) for h in hs)
        shade = 140 + int(115 * env)
        col = f"#{shade:02x}{shade:02x}{shade:02x}"
        d = rnd.uniform(1.6, 2.6)
        o.append(f'<rect x="{x0 + i*(bw+gap):.1f}" width="{bw}" fill="{col}"><animate attributeName="height" values="{vals}" dur="{d:.2f}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="y" values="{ys}" dur="{d:.2f}s" repeatCount="indefinite"/></rect>')
    o.append(f'<path d="M0 {H-3}H{W}" stroke="#2a2a2a"/>')
    save("cava.svg", svg(W, H, o))


# ------------------------------------------------------------------ typing line (own, dark background)
def typing():
    W, H = 1200, 64
    lines = ["kivi:~$ whoami", "AI Solutions & Cloud Engineer", "AWS · Serverless · GenAI · DevOps", "status: shipping an E2E-encrypted messenger"]
    cw, fs, per, hold, gap = 11.0, 18, .06, 1.6, .25
    o = [f'<rect width="{W}" height="{H}" fill="{BG}"/>']
    starts, t = [], 0.0
    for ln in lines:
        starts.append(t)
        t += len(ln) * per + hold + gap
    T = t
    defs = []
    for i, ln in enumerate(lines):
        n = len(ln)
        w = n * cw
        x0 = (W - w) / 2
        s0, s1 = starts[i], starts[i] + n * per + hold
        kts, ws = [0.0], [0.0]
        for k in range(n + 1):
            kts.append((s0 + k * per) / T); ws.append(k * cw)
        kts.append(s1 / T); ws.append(0.0)
        # dedupe monotonic keyTimes
        pairs = []
        for kt, wv in zip(kts, ws):
            if pairs and abs(pairs[-1][0] - kt) < 1e-6:
                pairs[-1] = (kt, wv)
            else:
                pairs.append((kt, wv))
        kt = ";".join(f"{a:.5f}" for a, _ in pairs)
        wv = ";".join(f"{b:.1f}" for _, b in pairs)
        xv = ";".join(f"{x0 + b + 3:.1f}" for _, b in pairs)
        op = ";".join("1" if (s0 / T - 1e-6) <= a < s1 / T else "0" for a, _ in pairs)
        defs.append(f'<clipPath id="ty{i}"><rect x="{x0:.1f}" y="0" width="0" height="{H}">'
                    f'<animate attributeName="width" values="{wv}" keyTimes="{kt}" calcMode="discrete" dur="{T:.2f}s" repeatCount="indefinite"/></rect></clipPath>')
        o.append(f'<g clip-path="url(#ty{i})">' + text(x0, 39, ln, fs, "#e6e6e6", extra=f'textLength="{w:.0f}" lengthAdjust="spacingAndGlyphs"') + '</g>')
        o.append(f'<rect y="22" width="10" height="22" fill="#e6e6e6" opacity="0">'
                 f'<animate attributeName="x" values="{xv}" keyTimes="{kt}" calcMode="discrete" dur="{T:.2f}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values="{op}" keyTimes="{kt}" calcMode="discrete" dur="{T:.2f}s" repeatCount="indefinite"/></rect>')
    save("typing.svg", svg(W, H, o, "".join(defs)))


if __name__ == "__main__":
    statusbar(); hero(); typing(); neofetch(); glitch(); stack(); monitor(); cava()
    for f in sorted(os.listdir(OUT)):
        print(f, os.path.getsize(f"{OUT}/{f}"))

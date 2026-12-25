"""Build the animated profile assets into assets/motion/ (light and dark, desktop and mobile).

Standard library only. Run from the repo root:  python scripts/build_motion.py

GitHub renders README SVGs through <img>, so no JavaScript runs; everything here
is CSS keyframes or SMIL. The 3D core is a geodesic sphere whose rotation is
precomputed in Python: it turns about a 5-fold symmetry axis, so 72 degrees of
rotation loops seamlessly with only 13 keyframes. Every animation stops under
prefers-reduced-motion.
"""

from __future__ import annotations

import math
from pathlib import Path

from build_svgs import CARDS, MONO, MW, PALETTE, SANS, W, card, card_mobile, chip, svg, t

OUT = Path(__file__).resolve().parent.parent / "assets" / "motion"

REDUCED = ("@media (prefers-reduced-motion: reduce){*{animation:none!important}"
           ".rm-hide{display:none}}")


# ---------------------------------------------------------------- 3D geometry
def _geodesic(freq=2):
    phi = (1 + 5 ** 0.5) / 2
    v = [(-1, phi, 0), (1, phi, 0), (-1, -phi, 0), (1, -phi, 0), (0, -1, phi), (0, 1, phi),
         (0, -1, -phi), (0, 1, -phi), (phi, 0, -1), (phi, 0, 1), (-phi, 0, -1), (-phi, 0, 1)]
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4),
         (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8),
         (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    norm = lambda a: tuple(c / math.sqrt(sum(x * x for x in a)) for c in a)
    verts = [norm(a) for a in v]
    index = {}

    def vid(p):
        key = tuple(round(c, 6) for c in p)
        if key not in index:
            index[key] = len(index)
        return index[key]

    pts, edges = {}, set()
    for a, b_, c in f:
        A, B, C = verts[a], verts[b_], verts[c]
        grid = {}
        for i in range(freq + 1):
            for j in range(freq + 1 - i):
                k = freq - i - j
                p = norm(tuple((i * A[n] + j * B[n] + k * C[n]) / freq for n in range(3)))
                grid[i, j] = vid(p)
                pts[grid[i, j]] = p
        for i in range(freq + 1):
            for j in range(freq + 1 - i):
                for di, dj in ((1, 0), (0, 1), (-1, 1)):
                    q = (i + di, j + dj)
                    if q in grid:
                        edges.add(tuple(sorted((grid[i, j], grid[q]))))
    return [pts[i] for i in range(len(pts))], sorted(edges)


def _rot_to_y(a):
    """Rotation matrix taking unit vector a onto +y."""
    ax, ay, az = a
    # axis = a x y, angle = acos(a.y)
    kx, ky, kz = -az, 0.0, ax
    s = math.sqrt(kx * kx + kz * kz)
    if s < 1e-9:
        return ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    kx, kz = kx / s, kz / s
    c, sn = ay, s
    return tuple(tuple((c if i == j else 0) + sn * K + (1 - c) * kk for j, (K, kk) in enumerate(row))
                 for i, row in enumerate([
                     [(0, kx * kx), (-kz, kx * ky), (ky, kx * kz)],
                     [(kz, ky * kx), (0, ky * ky), (-kx, ky * kz)],
                     [(-ky, kz * kx), (kx, kz * ky), (0, kz * kz)]]))


def _mul(m, p):
    return tuple(sum(m[i][j] * p[j] for j in range(3)) for i in range(3))


def core(cx, cy, r, p, dur=7.0, uid="c"):
    """A rotating geodesic sphere: back edges dim, front edges bright, nodes sized by depth."""
    verts, edges = _geodesic(2)
    align = _rot_to_y(verts[0])
    verts = [_mul(align, v) for v in verts]
    tilt = math.radians(-22)
    frames = 13  # 0..72 degrees; frame 12 is the symmetric image of frame 0
    proj = []
    for fi in range(frames):
        th = math.radians(72 * fi / (frames - 1))
        cs, sn, ct, st = math.cos(th), math.sin(th), math.cos(tilt), math.sin(tilt)
        out = []
        for x, y, z in verts:
            x, z = x * cs + z * sn, -x * sn + z * cs          # spin about y
            y, z = y * ct - z * st, y * st + z * ct           # tilt toward viewer
            k = 3.6 / (3.6 - z)                               # mild perspective
            out.append((cx + x * r * k, cy - y * r * k, z))
        proj.append(out)

    def layer(front):
        ds = []
        for fr in proj:
            seg = []
            for a, b_ in edges:
                (x1, y1, z1), (x2, y2, z2) = fr[a], fr[b_]
                if ((z1 + z2) / 2 >= -0.05) == front:
                    seg.append(f"M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}")
                else:  # collapse to a zero-length segment, invisible with butt caps
                    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
                    seg.append(f"M{mx:.1f} {my:.1f}L{mx:.1f} {my:.1f}")
            ds.append("".join(seg))
        return ds

    back, frontd = layer(False), layer(True)
    anim = lambda attr, vals: (f'<animate attributeName="{attr}" dur="{dur}s" repeatCount="indefinite" '
                               f'values="{";".join(vals)}"/>')
    out = [f'<defs><radialGradient id="{uid}glow"><stop offset="0" stop-color="{p["allow"]}" stop-opacity=".55"/>'
           f'<stop offset=".45" stop-color="{p["allow"]}" stop-opacity=".12"/>'
           f'<stop offset="1" stop-color="{p["allow"]}" stop-opacity="0"/></radialGradient>'
           f'<radialGradient id="{uid}nuc"><stop offset="0" stop-color="{p["text"]}" stop-opacity=".9"/>'
           f'<stop offset=".35" stop-color="{p["allow"]}" stop-opacity=".8"/>'
           f'<stop offset="1" stop-color="{p["allow"]}" stop-opacity="0"/></radialGradient></defs>',
           f'<circle cx="{cx}" cy="{cy}" r="{r * 1.75:.0f}" fill="url(#{uid}glow)" class="breathe"/>',
           f'<path d="{back[0]}" fill="none" stroke="{p["allow"]}" stroke-opacity=".22" stroke-width="1.1">'
           f'{anim("d", back)}</path>',
           f'<circle cx="{cx}" cy="{cy}" r="{r * 0.42:.0f}" fill="url(#{uid}nuc)" class="nucleus"/>',
           f'<path d="{frontd[0]}" fill="none" stroke="{p["allow"]}" stroke-opacity=".85" stroke-width="1.7">'
           f'{anim("d", frontd)}</path>']
    for i in range(len(verts)):
        xs = [f"{fr[i][0]:.1f}" for fr in proj]
        ys = [f"{fr[i][1]:.1f}" for fr in proj]
        rs = [f"{1.4 + 1.9 * (fr[i][2] + 1) / 2:.2f}" for fr in proj]
        os_ = [f"{0.2 + 0.8 * max(0, (fr[i][2] + 1) / 2) ** 1.5:.2f}" for fr in proj]
        out.append(f'<circle cx="{xs[0]}" cy="{ys[0]}" r="{rs[0]}" fill="{p["text"]}" opacity="{os_[0]}">'
                   + anim("cx", xs) + anim("cy", ys) + anim("r", rs) + anim("opacity", os_) + "</circle>")
    return "".join(out)


def orbit(cx, cy, rx, ry, p, half, dur=9.0):
    """Verdict packets orbiting the core. half='back' draws the far arc, 'front' the near arc + packets."""
    d = f"M{cx - rx} {cy}A{rx} {ry} 0 0 1 {cx + rx} {cy}A{rx} {ry} 0 0 1 {cx - rx} {cy}"
    if half == "back":
        return (f'<g transform="rotate(-14 {cx} {cy})"><path d="M{cx - rx} {cy}A{rx} {ry} 0 0 1 {cx + rx} {cy}" '
                f'fill="none" stroke="{p["muted"]}" stroke-opacity=".35" stroke-width="1.2" stroke-dasharray="3 7"/></g>')
    out = [f'<g transform="rotate(-14 {cx} {cy})"><path d="M{cx + rx} {cy}A{rx} {ry} 0 0 1 {cx - rx} {cy}" '
           f'fill="none" stroke="{p["muted"]}" stroke-opacity=".6" stroke-width="1.4" stroke-dasharray="3 7">'
           f'<animate attributeName="stroke-dashoffset" values="0;-20" dur="1.6s" repeatCount="indefinite"/></path>']
    for k, col in enumerate((p["allow"], p["confirm"], p["block"])):
        begin = f"-{dur * k / 3:.2f}s"
        out.append(f'<circle r="5" fill="{col}"><animateMotion dur="{dur}s" begin="{begin}" repeatCount="indefinite" path="{d}"/>'
                   f'<animate attributeName="opacity" values=".25;.25;1;1" keyTimes="0;.5;.5;1" calcMode="discrete" '
                   f'dur="{dur}s" begin="{begin}" repeatCount="indefinite"/>'
                   f'<animate attributeName="r" values="3;3;5.5;5.5" keyTimes="0;.5;.5;1" calcMode="discrete" '
                   f'dur="{dur}s" begin="{begin}" repeatCount="indefinite"/></circle>')
    out.append("</g>")
    return "".join(out)


def ripples(cx, cy, rx, ry, p):
    out = []
    for k in range(3):
        out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{p["allow"]}" stroke-width="1.2" '
                   f'class="ripple" style="animation-delay:{k * 1.33:.2f}s"/>')
    return "".join(out)


# ---------------------------------------------------------------- typing line
PHRASES = ["agent firewalls: 0 of 20 injections got through",
           "test checkers that catch 36 of 37 weakened tests",
           "LLM apps that say \u201cto be confirmed\u201d, not guess"]


def typing(x, y, size, p, uid="ty", phrases=PHRASES):
    cw = size * 0.6
    tx = x + cw * 2  # after the prompt
    times, widths, shown = [0.0], [0], [0]
    now = 0.0
    for i, ph in enumerate(phrases):
        for k in range(1, len(ph) + 1):
            now += 0.05
            times.append(now); widths.append(k); shown.append(i)
        now += 2.2
        for k in range(len(ph) - 1, -1, -1):
            now += 0.022
            times.append(now); widths.append(k); shown.append(i)
        now += 0.4
        times.append(now); widths.append(0); shown.append((i + 1) % len(phrases))
    total = now
    kt = ";".join(f"{tm / total:.5f}" for tm in times)
    wv = ";".join(f"{w * cw:.1f}" for w in widths)
    xv = ";".join(f"{tx + w * cw + 1:.1f}" for w in widths)
    out = [f'<defs><clipPath id="{uid}"><rect x="{tx}" y="{y - size}" width="0" height="{size * 1.5}">'
           f'<animate attributeName="width" values="{wv}" keyTimes="{kt}" calcMode="discrete" dur="{total:.2f}s" repeatCount="indefinite"/>'
           f'</rect></clipPath></defs>',
           t(x, y, ">", size, p["allow"], 700, MONO)]
    for i, ph in enumerate(phrases):
        vis = ";".join("1" if s == i else "0" for s in shown)
        out.append(f'<g clip-path="url(#{uid})" opacity="{1 if i == 0 else 0}">'
                   f'<animate attributeName="opacity" values="{vis}" keyTimes="{kt}" calcMode="discrete" dur="{total:.2f}s" repeatCount="indefinite"/>'
                   + t(tx, y, ph, size, p["text"], 500, MONO,
                       extra=f' textLength="{len(ph) * cw:.1f}" lengthAdjust="spacingAndGlyphs"') + "</g>")
    out.append(f'<rect x="{tx + 1}" y="{y - size * 0.82:.1f}" width="{size * 0.5:.1f}" height="{size * 1.0:.1f}" fill="{p["allow"]}" class="blink">'
               f'<animate attributeName="x" values="{xv}" keyTimes="{kt}" calcMode="discrete" dur="{total:.2f}s" repeatCount="indefinite"/></rect>')
    # Static fallback for reduced motion: the first phrase, fully typed.
    return "".join(out)


# ---------------------------------------------------------------- trust-boundary pipeline
def pipeline(x0, y, p, scale=1.0, dur=9.0):
    s = scale
    ib = (x0, 180 * s)                     # input box x, width
    gx, gw = x0 + 234 * s, 310 * s         # gate
    ax, aw = gx + gw + 50 * s, 170 * s     # action box
    h = 60 * s
    cy = y + h / 2
    out = [f'<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto">'
           f'<path d="M0 0L10 5L0 10z" fill="{p["muted"]}"/></marker></defs>',
           f'<rect x="{ib[0]}" y="{y}" width="{ib[1]}" height="{h}" rx="10" fill="{p["inset"]}" stroke="{p["line"]}" stroke-width="1.5" stroke-dasharray="6 5"/>',
           t(ib[0] + ib[1] / 2, cy + 6 * s, "untrusted input", 17 * s, p["muted"], 500, MONO, "middle"),
           f'<line x1="{ib[0] + ib[1]}" y1="{cy}" x2="{gx - 4}" y2="{cy}" stroke="{p["muted"]}" stroke-width="2" marker-end="url(#arr)"/>',
           f'<rect x="{gx}" y="{y - 8 * s}" width="{gw}" height="{h + 16 * s}" rx="12" fill="{p["inset"]}" stroke="{p["allow"]}" stroke-width="2"/>',
           t(gx + gw / 2, y - 16 * s, "TRUST BOUNDARY", 12 * s, p["allow"], 700, MONO, "middle", ' letter-spacing="3"'),
           f'<line x1="{gx + gw}" y1="{cy}" x2="{ax - 4}" y2="{cy}" stroke="{p["muted"]}" stroke-width="2" marker-end="url(#arr)"/>',
           f'<rect x="{ax}" y="{y}" width="{aw}" height="{h}" rx="10" fill="{p["inset"]}" stroke="{p["line"]}" stroke-width="1.5"/>',
           t(ax + aw / 2, cy + 6 * s, "safe action", 17 * s, p["text"], 600, MONO, "middle")]
    verdicts = (("ALLOW", "allow"), ("CONFIRM", "confirm"), ("BLOCK", "block"))
    fs = 15 * s
    widths = [chip(0, 0, lab, p[c], fs)[1] for lab, c in verdicts]
    cx = gx + (gw - sum(widths) - 20 * s) / 2
    # each verdict owns a third of the cycle; its chip flashes when its packet reaches the gate
    for k, ((lab, c), w) in enumerate(zip(verdicts, widths)):
        sv, _ = chip(cx, cy - (fs + 18) / 2, lab, p[c], fs)
        t0 = k / 3
        hit = t0 + 0.30 / 3
        vals = "0;0;1;0;0"
        kt = f"0;{hit:.3f};{hit + 0.02:.3f};{min(t0 + 0.75 / 3, 0.999):.3f};1"
        out.append(f'<g>{sv}<rect x="{cx}" y="{cy - (fs + 18) / 2}" width="{w}" height="{fs + 18}" rx="{(fs + 18) / 2}" '
                   f'fill="{p[c]}" opacity="0"><animate attributeName="opacity" values="{vals.replace("1", ".55")}" keyTimes="{kt}" '
                   f'dur="{dur}s" repeatCount="indefinite"/></rect></g>')
        cx += w + 10 * s
    # packets
    xs, xe = ib[0] + ib[1], gx
    xo, xa = gx + gw, ax
    for k, (lab, c) in enumerate(verdicts):
        t0 = k / 3
        seg = lambda f: t0 + f / 3
        # (time fraction, cx, opacity, r): hidden and parked until this packet's third of the cycle
        if c == "block":
            keys = [(seg(0), xs, 1, 5), (seg(0.30), xe - 6, 1, 5), (seg(0.55), xe - 6, 0, 18)]
        else:
            hold = 0.45 if c == "confirm" else 0.32
            keys = [(seg(0), xs, 1, 5), (seg(0.30), xe, 1, 5), (seg(0.301), xe, 0, 5), (seg(hold), xe, 0, 5),
                    (seg(hold + 0.001), xo, 1, 5), (seg(0.9), xa - 6, 1, 5), (seg(0.95), xa - 6, 0, 5)]
        if keys[0][0] > 0:
            keys = [(0, xs, 0, 5), (keys[0][0] - 0.001, xs, 0, 5)] + keys
        if keys[-1][0] < 1:
            keys.append((1, keys[-1][1], 0, 5))
        kts = ";".join(f"{k_[0]:.4f}" for k_ in keys)
        val = lambda i, f=str: ";".join(f(k_[i]) for k_ in keys)
        num = lambda v: f"{v:.1f}"
        out.append(f'<circle cx="{xs}" cy="{cy}" r="{5 * s}" fill="{p[c]}" opacity="0">'
                   f'<animate attributeName="cx" values="{val(1, num)}" keyTimes="{kts}" dur="{dur}s" repeatCount="indefinite"/>'
                   f'<animate attributeName="opacity" values="{val(2)}" keyTimes="{kts}" dur="{dur}s" repeatCount="indefinite"/>'
                   f'<animate attributeName="r" values="{";".join(num(k_[3] * s) for k_ in keys)}" keyTimes="{kts}" dur="{dur}s" repeatCount="indefinite"/></circle>')
    return "".join(out)


# ---------------------------------------------------------------- shared background
def backdrop(w, h, p, dark):
    a1, a2 = (".20", ".14") if dark else (".10", ".07")
    return (f'<defs>'
            f'<pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="{p["grid"]}"/></pattern>'
            f'<radialGradient id="au1"><stop offset="0" stop-color="{p["allow"]}" stop-opacity="{a1}"/><stop offset="1" stop-color="{p["allow"]}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="au2"><stop offset="0" stop-color="{p["confirm"]}" stop-opacity="{a2}"/><stop offset="1" stop-color="{p["confirm"]}" stop-opacity="0"/></radialGradient>'
            f'<clipPath id="frame"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="18"/></clipPath>'
            f'<linearGradient id="edge" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{p["allow"]}" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="{p["allow"]}"/><stop offset="1" stop-color="{p["allow"]}" stop-opacity="0"/></linearGradient>'
            f'</defs>'
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="18" fill="{p["panel"]}"/>'
            f'<g clip-path="url(#frame)">'
            f'<ellipse cx="{w * 0.78:.0f}" cy="{h * 0.35:.0f}" rx="{w * 0.42:.0f}" ry="{h * 0.8:.0f}" fill="url(#au1)" class="drift1"/>'
            f'<ellipse cx="{w * 0.12:.0f}" cy="{h * 0.95:.0f}" rx="{w * 0.35:.0f}" ry="{h * 0.6:.0f}" fill="url(#au2)" class="drift2"/>'
            f'<rect width="{w}" height="{h}" fill="url(#dots)"/>'
            f'<rect x="0" y="0" width="{w * 0.35:.0f}" height="2" fill="url(#edge)" class="sweep"/>'
            f'</g>'
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="18" fill="none" stroke="{p["line"]}" stroke-width="2"/>')


def name_gradient(p, w):
    return (f'<defs><linearGradient id="ng" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{w}" y2="0">'
            f'<stop offset="0" stop-color="{p["text"]}"/><stop offset=".42" stop-color="{p["text"]}"/>'
            f'<stop offset=".5" stop-color="{p["allow"]}"/><stop offset=".58" stop-color="{p["text"]}"/>'
            f'<stop offset="1" stop-color="{p["text"]}"/>'
            f'<animateTransform attributeName="gradientTransform" type="translate" values="-{w};{w};{w}" keyTimes="0;.55;1" '
            f'dur="7s" repeatCount="indefinite"/></linearGradient></defs>')


HERO_CSS = ("<style>"
            ".drift1{animation:d1 16s ease-in-out infinite alternate}"
            "@keyframes d1{to{transform:translate(-90px,40px)}}"
            ".drift2{animation:d2 19s ease-in-out infinite alternate}"
            "@keyframes d2{to{transform:translate(120px,-50px)}}"
            ".sweep{animation:sw 6s linear infinite}"
            "@keyframes sw{from{transform:translateX(-40%)}to{transform:translateX(330%)}}"
            ".blink{animation:bl 1s steps(1) infinite}@keyframes bl{50%{opacity:0}}"
            ".live{animation:lv 2s ease-in-out infinite}@keyframes lv{50%{opacity:.25}}"
            ".breathe{transform-box:fill-box;transform-origin:center;animation:br 4s ease-in-out infinite}"
            "@keyframes br{50%{transform:scale(1.12);opacity:.7}}"
            ".nucleus{transform-box:fill-box;transform-origin:center;animation:nu 2.4s ease-in-out infinite}"
            "@keyframes nu{50%{transform:scale(.8);opacity:.6}}"
            ".ripple{transform-box:fill-box;transform-origin:center;opacity:0;animation:rp 4s ease-out infinite}"
            "@keyframes rp{0%{transform:scale(.4);opacity:.7}100%{transform:scale(1.5);opacity:0}}"
            ".rise{animation:rise .9s cubic-bezier(.2,.8,.2,1) backwards}"
            "@keyframes rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}"
            + REDUCED.replace("*{animation:none!important}", "*{animation:none!important}.rise{opacity:1}")
            + "</style>")

LABEL = ("Shriram Baskaran, Applied AI Engineer, Chennai, India. I build the checks that sit between AI "
         "models and the real world: agent firewalls, test-integrity checkers and grounded LLM apps.")


def eyebrow(x, y, size, p, text):
    return (f'<circle cx="{x + 6}" cy="{y - size * 0.35:.1f}" r="{size * 0.32:.1f}" fill="{p["allow"]}" class="live"/>'
            + t(x + 22, y, text, size, p["muted"], 600, MONO, extra=' letter-spacing="2"'))


def hero(p, dark):
    h = 470
    cx, cy, r = 985, 222, 128
    b = [backdrop(W, h, p, dark), name_gradient(p, W),
         ripples(cx, cy + r + 54, 150, 24, p),
         orbit(cx, cy, 200, 50, p, "back"),
         core(cx, cy, r, p),
         orbit(cx, cy, 200, 50, p, "front"),
         '<g class="rise">', eyebrow(56, 74, 17, p, "OPEN TO WORK  ·  CHENNAI, INDIA  ·  RAISED IN MUSCAT"), '</g>',
         '<g class="rise" style="animation-delay:.12s">',
         t(52, 156, "Shriram Baskaran", 76, "url(#ng)", 800, extra=' letter-spacing="-1.5"'), '</g>',
         '<g class="rise" style="animation-delay:.24s">',
         t(56, 208, "Applied AI Engineer", 32, p["allow"], 600),
         t(372, 208, "·  agent safety · grounded LLMs · evaluation", 22, p["muted"], 500), '</g>',
         '<g class="rise" style="animation-delay:.36s">', typing(56, 268, 22, p), '</g>',
         '<g class="rise" style="animation-delay:.48s">', pipeline(56, 350, p), '</g>']
    return svg(h, LABEL, "".join(b), HERO_CSS)


def hero_mobile(p, dark):
    h = 596
    cx, cy, r = 300, 345, 92
    phrases = ["0 of 20 injections got through",
               "caught 36 of 37 weakened tests",
               "says \u201cto be confirmed\u201d, not guess"]
    b = [backdrop(MW, h, p, dark), name_gradient(p, MW),
         ripples(cx, cy + r + 40, 110, 18, p),
         orbit(cx, cy, 150, 38, p, "back"),
         core(cx, cy, r, p),
         orbit(cx, cy, 150, 38, p, "front"),
         '<g class="rise">', eyebrow(30, 52, 13, p, "OPEN TO WORK · CHENNAI, INDIA"), '</g>',
         '<g class="rise" style="animation-delay:.12s">',
         t(28, 116, "Shriram Baskaran", 56, "url(#ng)", 800, extra=' letter-spacing="-1"'), '</g>',
         '<g class="rise" style="animation-delay:.24s">',
         t(30, 160, "Applied AI Engineer", 28, p["allow"], 600), '</g>',
         '<g class="rise" style="animation-delay:.36s">', typing(30, 210, 20, p, "tym", phrases), '</g>',
         '<g class="rise" style="animation-delay:.48s">', pipeline(30, 516, p, scale=0.735), '</g>']
    return svg(h, LABEL, "".join(b), HERO_CSS, w=MW)


# ---------------------------------------------------------------- awards strip
AWARDS = [("SPECIAL CATEGORY WINNER", "Rush 24-Hour National", "Hackathon 2026", "Team Lead", "confirm"),
          ("BEST INDUSTRIAL INNOVATION", "Industry Innovation", "Hackathon 2026", "Team Lead", "allow"),
          ("1ST PRIZE", "Build Your 1st AI", "Automation with n8n", "Builder", "block")]

AWARD_CSS = ("<style>"
             ".shine{animation:sh 7s ease-in-out infinite}"
             "@keyframes sh{0%{transform:translateX(-260px) skewX(-20deg)}35%,100%{transform:translateX(520px) skewX(-20deg)}}"
             ".rise{animation:rise .8s cubic-bezier(.2,.8,.2,1) backwards}"
             "@keyframes rise{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}"
             ".spin{transform-box:fill-box;transform-origin:center;animation:spin 14s linear infinite}"
             "@keyframes spin{to{transform:rotate(360deg)}}"
             + REDUCED.replace("*{animation:none!important}", "*{animation:none!important}.rise{opacity:1}")
             + "</style>")


def medal(x, y, col, p):
    return (f'<path d="M{x - 13} {y - 34}L{x - 4} {y - 10}L{x + 4} {y - 10}L{x + 13} {y - 34}" fill="none" stroke="{col}" stroke-width="3" stroke-linejoin="round"/>'
            f'<circle cx="{x}" cy="{y + 8}" r="20" fill="{col}" fill-opacity=".15" stroke="{col}" stroke-width="2.5"/>'
            f'<circle cx="{x}" cy="{y + 8}" r="27" fill="none" stroke="{col}" stroke-opacity=".5" stroke-width="1.2" stroke-dasharray="2 5" class="spin"/>'
            f'<path d="M{x} {y - 2}l3.1 6.3 6.9 1-5 4.9 1.2 6.9-6.2-3.3-6.2 3.3 1.2-6.9-5-4.9 6.9-1z" fill="{col}"/>')


def award_card(x, y, w, h, a, p, i, uid):
    title, l1, l2, role, col = a
    c = p[col]
    return (f'<g class="rise" style="animation-delay:{i * 0.15:.2f}s">'
            f'<defs><clipPath id="{uid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14"/></clipPath></defs>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{p["inset"]}" stroke="{p["line"]}" stroke-width="1.5"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="3" fill="{c}" clip-path="url(#{uid})"/>'
            f'<g clip-path="url(#{uid})"><rect x="{x}" y="{y}" width="70" height="{h}" fill="{c}" opacity=".08" class="shine" '
            f'style="animation-delay:{i * 1.2:.1f}s"/></g>'
            + medal(x + 50, y + h / 2 - 6, c, p)
            + t(x + 96, y + 44, title, 13.5, c, 700, MONO, extra=' letter-spacing="1.4"')
            + t(x + 96, y + 76, l1, 19, p["text"], 600)
            + t(x + 96, y + 100, l2, 19, p["text"], 600)
            + t(x + 96, y + 132, role.upper(), 12.5, p["muted"], 600, MONO, extra=' letter-spacing="2"')
            + "</g>")


def awards(p):
    h, gap = 176, 18
    w = (W - 2 * gap) / 3
    label = "Recognition: " + "; ".join(f"{a[3]}, {a[0].title()}, {a[1]} {a[2]}" for a in AWARDS)
    b = [award_card(i * (w + gap) + 1, 1, w - 2, h - 2, a, p, i, f"aw{i}") for i, a in enumerate(AWARDS)]
    return svg(h, label, "".join(b), AWARD_CSS)


def awards_mobile(p):
    ch, gap = 156, 14
    h = 3 * ch + 2 * gap
    label = "Recognition: " + "; ".join(f"{a[3]}, {a[0].title()}, {a[1]} {a[2]}" for a in AWARDS)
    b = [award_card(1, i * (ch + gap) + 1, MW - 2, ch - 2, a, p, i, f"aw{i}") for i, a in enumerate(AWARDS)]
    return svg(h, label, "".join(b), AWARD_CSS, w=MW)


# ---------------------------------------------------------------- stack panel
STACK = [("LLM SYSTEMS", ["RAG", "Sentence Transformers", "ChromaDB", "Groq", "Gemini", "LiteLLM", "Vercel AI SDK", "Pydantic", "Zod"], "allow"),
         ("AGENTS & SECURITY", ["Dual-LLM isolation", "Tool-call governance", "Prompt-injection detection", "Playwright agents"], "block"),
         ("EVALUATION", ["pytest", "Vitest", "fast-check", "Ablation harnesses", "Bootstrap CIs"], "confirm"),
         ("MACHINE LEARNING", ["scikit-learn", "XGBoost", "LightGBM", "pandas", "NumPy", "Matplotlib", "Streamlit"], "allow"),
         ("BACKEND & DATA", ["FastAPI", "WebSockets", "PostgreSQL", "TimescaleDB", "SQLite", "Supabase", "Firebase"], "muted"),
         ("FRONTEND", ["TypeScript", "Next.js", "React", "Leaflet"], "muted"),
         ("LANGUAGES", ["Python", "TypeScript", "Java", "SQL", "C"], "muted"),
         ("TOOLING", ["Git", "GitHub Actions", "Docker", "Linux"], "muted")]

STACK_CSS = ("<style>"
             ".pill{animation:pop .5s cubic-bezier(.2,.8,.2,1) backwards}"
             "@keyframes pop{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}"
             ".scanline{animation:sl 7s linear infinite}"
             "@keyframes sl{from{transform:translateY(0)}to{transform:translateY(var(--h))}}"
             ".blink{animation:bl 1s steps(1) infinite}@keyframes bl{50%{opacity:0}}"
             + REDUCED.replace("*{animation:none!important}", "*{animation:none!important}.pill{opacity:1}")
             + "</style>")


def _pills(items, x0, xmax, y, col, p, size, start_delay, line_h):
    out, x, n = [], x0, 0
    for it in items:
        w = len(it) * size * 0.62 + 26
        if x + w > xmax and x > x0:
            x, y, n = x0, y + line_h, n + 1
        out.append(f'<g class="pill" style="animation-delay:{start_delay:.2f}s">'
                   f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{size + 16}" rx="{(size + 16) / 2}" '
                   f'fill="{col}" fill-opacity=".10" stroke="{col}" stroke-opacity=".55" stroke-width="1.2"/>'
                   + t(x + w / 2, y + size + 3.5, it, size, p["text"], 500, MONO, "middle") + "</g>")
        x += w + 10
        start_delay += 0.04
    return out, y, start_delay


def stack(p, width=W, mobile=False):
    size, line_h = (15, 42) if not mobile else (14, 38)
    label_w = 0 if mobile else 250
    rows, y, delay = [], 92, 0.2
    for name, items, col in STACK:
        c = p[col]
        if mobile:
            rows.append(t(30, y + 14, name, 13, c if col != "muted" else p["muted"], 700, MONO, extra=' letter-spacing="2"'))
            y += 26
            pills, y_end, delay = _pills(items, 30, width - 30, y, c, p, size, delay, line_h)
        else:
            rows.append(t(48, y + 21, name, 14, c if col != "muted" else p["muted"], 700, MONO, extra=' letter-spacing="2"'))
            pills, y_end, delay = _pills(items, 48 + label_w, width - 48, y, c, p, size, delay, line_h)
        rows += pills
        y = y_end + line_h + (10 if mobile else 6)
    h = y + 14
    head = [f'<defs><clipPath id="fr"><rect x="1" y="1" width="{width - 2}" height="{h - 2}" rx="18"/></clipPath>'
            f'<linearGradient id="sg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{p["allow"]}" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="{p["allow"]}" stop-opacity=".09"/></linearGradient></defs>',
            f'<rect x="1" y="1" width="{width - 2}" height="{h - 2}" rx="18" fill="{p["panel"]}" stroke="{p["line"]}" stroke-width="2"/>',
            f'<g clip-path="url(#fr)"><rect x="0" y="-60" width="{width}" height="60" fill="url(#sg)" class="scanline" style="--h:{h + 60}px"/></g>']
    for k, col in enumerate(("block", "confirm", "allow")):
        head.append(f'<circle cx="{34 + k * 20}" cy="36" r="6" fill="{p[col]}" fill-opacity=".85"/>')
    head.append(t(110, 41, "~/shriram $ cat stack.yml", 15, p["muted"], 500, MONO))
    head.append(f'<rect x="{110 + 25 * 15 * 0.6 + 4:.0f}" y="28" width="8" height="16" fill="{p["allow"]}" class="blink"/>')
    head.append(f'<line x1="1" y1="62" x2="{width - 1}" y2="62" stroke="{p["line"]}" stroke-width="1.5"/>')
    label = "Stack. " + ". ".join(f"{n.title()}: {', '.join(i)}" for n, i, _ in STACK) + "."
    return svg(h, label, "".join(head + rows), STACK_CSS, w=width)


# ---------------------------------------------------------------- footer
def footer(p, width=W):
    h = 150 if width == W else 170
    pts = []
    for i in range(0, width * 2 + 1, 6):
        x = i
        k = (i % 300)
        yy = 0
        if 120 < k < 180:  # a heartbeat-style blip every 300px
            u = (k - 120) / 60
            yy = -math.sin(u * math.pi * 2) * 22 * math.exp(-((u - 0.3) ** 2) * 12)
        pts.append(f"{x},{yy:.1f}")
    wave = " ".join(pts)
    small = width != W
    b = [f'<defs><linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="{p["allow"]}" stop-opacity="0"/>'
         f'<stop offset=".2" stop-color="{p["allow"]}"/><stop offset=".8" stop-color="{p["allow"]}"/>'
         f'<stop offset="1" stop-color="{p["allow"]}" stop-opacity="0"/></linearGradient>'
         f'<mask id="m"><rect width="{width}" height="{h}" fill="url(#fade)"/></mask></defs>',
         f'<g mask="url(#m)"><g transform="translate(0 {h - 34})"><polyline points="{wave}" fill="none" stroke="{p["allow"]}" '
         f'stroke-width="2" stroke-linejoin="round"><animateTransform attributeName="transform" type="translate" '
         f'values="0 0;-300 0" dur="3s" repeatCount="indefinite"/></polyline></g></g>',
         t(width / 2, 52 if small else 58, "Open to Applied AI engineering roles", 26 if small else 34, p["text"], 700, SANS, "middle"),
         t(width / 2, 88 if small else 92, "agent safety  ·  grounded LLM systems  ·  evaluation", 14 if small else 17, p["muted"], 500, MONO, "middle")]
    return svg(h, "Open to Applied AI engineering roles: agent safety, grounded LLM systems and evaluation.", "".join(b),
               "<style>" + REDUCED + "</style>", w=width)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for scheme, p in PALETTE.items():
        dark = scheme == "dark"
        files = {f"hero-{scheme}.svg": hero(p, dark), f"hero-mobile-{scheme}.svg": hero_mobile(p, dark),
                 f"awards-{scheme}.svg": awards(p), f"awards-mobile-{scheme}.svg": awards_mobile(p),
                 f"stack-{scheme}.svg": stack(p), f"stack-mobile-{scheme}.svg": stack(p, MW, True),
                 f"footer-{scheme}.svg": footer(p), f"footer-mobile-{scheme}.svg": footer(p, MW)}
        for c in CARDS:
            files[f'card-{c["slug"]}-{scheme}.svg'] = card(c, p, animate=True)
            files[f'card-{c["slug"]}-mobile-{scheme}.svg'] = card_mobile(c, p, animate=True)
        for name, body in files.items():
            (OUT / name).write_text(body, encoding="utf-8")
    for f in sorted(OUT.glob("*.svg")):
        print(f"{f.stat().st_size / 1024:7.1f} KB  {f.name}")


if __name__ == "__main__":
    main()

"""Build the profile's SVGs (header + project cards) in light and dark.

Standard library only. Run from the repo root:  python scripts/build_svgs.py
Every number on a card is copied from the project's own committed results;
the `source` line on each card names where it comes from.
"""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"

SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Consolas, 'Liberation Mono', Menlo, monospace"

# One palette, two schemes. Semantic colours mirror the verdicts in the projects:
# ALLOW (teal), CONFIRM (amber), BLOCK (red).
PALETTE = {
    "dark": dict(bg="#0B0F14", panel="#111821", inset="#0E141C", line="#243041",
                 text="#E6EDF3", muted="#9AA7B6", allow="#3DD6D0", confirm="#F5B841",
                 block="#FF6B6B", grid="#1A2330", track="#1C2633"),
    "light": dict(bg="#FFFFFF", panel="#F6F8FA", inset="#FFFFFF", line="#D0D7DE",
                  text="#0D1117", muted="#57606A", allow="#0A7C78", confirm="#9A6700",
                  block="#CF222E", grid="#E6EAEF", track="#E6EAEF"),
}

W = 1200  # every asset shares this width, so they scale together on any screen


def t(x, y, s, size, fill, weight=400, family=SANS, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{extra}>{escape(s)}</text>')


def chip(x, y, label, color, size=18):
    w = int(len(label) * size * 0.62) + 32
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{size + 18}" rx="{(size + 18) // 2}" '
            f'fill="{color}" fill-opacity="0.12" stroke="{color}" stroke-width="1.5"/>'
            + t(x + w / 2, y + size + 3, label, size, color, 700, MONO, "middle",
                ' letter-spacing="1.5"')), w


def svg(h, label, body, style="", w=W):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(label)}"><title>{escape(label)}</title>'
            f'{style}{body}</svg>\n')


def header(p):
    h = 400
    label = ("Shriram Baskaran, Applied AI Engineer, Chennai. I build the checks that sit "
             "between AI models and the real world.")
    style = (
        "<style>"
        ".pulse{animation:flow 5s ease-in-out infinite}"
        "@keyframes flow{0%{transform:translateX(0);opacity:0}6%{opacity:1}"
        "30%{transform:translateX(132px);opacity:1}34%{opacity:0}"
        "62%{transform:translateX(552px);opacity:0}66%{opacity:1}"
        "92%{transform:translateX(662px);opacity:1}100%{transform:translateX(662px);opacity:0}}"
        "@media (prefers-reduced-motion: reduce){.pulse{animation:none;opacity:0}}"
        "</style>")
    b = [f'<defs><pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse">'
         f'<circle cx="2" cy="2" r="1.2" fill="{p["grid"]}"/></pattern>'
         f'<marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto">'
         f'<path d="M0 0L10 5L0 10z" fill="{p["muted"]}"/></marker></defs>',
         f'<rect x="1" y="1" width="{W - 2}" height="{h - 2}" rx="18" fill="{p["panel"]}" stroke="{p["line"]}" stroke-width="2"/>',
         f'<rect x="1" y="1" width="{W - 2}" height="{h - 2}" rx="18" fill="url(#dots)"/>',
         t(56, 74, "CHENNAI, INDIA  ·  RAISED IN MUSCAT, OMAN", 19, p["muted"], 600, MONO, extra=' letter-spacing="2"'),
         t(52, 154, "Shriram Baskaran", 78, p["text"], 700, extra=' letter-spacing="-1.5"'),
         t(56, 210, "Applied AI Engineer", 36, p["allow"], 600),
         t(56, 260, "I build the checks that sit between AI models and the real world.", 28, p["text"], 400)]
    # Trust-boundary strip: input -> boundary (ALLOW / CONFIRM / BLOCK) -> action
    y = 304
    b.append(f'<rect x="56" y="{y}" width="242" height="60" rx="10" fill="{p["inset"]}" stroke="{p["line"]}" stroke-width="1.5" stroke-dasharray="6 5"/>')
    b.append(t(177, y + 37, "untrusted input", 20, p["muted"], 500, MONO, "middle"))
    b.append(f'<line x1="300" y1="{y + 30}" x2="428" y2="{y + 30}" stroke="{p["muted"]}" stroke-width="2" marker-end="url(#arr)"/>')
    b.append(f'<rect x="432" y="{y - 8}" width="420" height="76" rx="12" fill="{p["inset"]}" stroke="{p["allow"]}" stroke-width="2"/>')
    verdicts = (("ALLOW", p["allow"]), ("CONFIRM", p["confirm"]), ("BLOCK", p["block"]))
    total = sum(chip(0, 0, lab, col, 17)[1] for lab, col in verdicts) + 14 * 2
    cx = 432 + (420 - total) / 2
    for lab, col in verdicts:
        s, w = chip(cx, y + 12, lab, col, 17)
        b.append(s)
        cx += w + 14
    b.append(f'<line x1="852" y1="{y + 30}" x2="960" y2="{y + 30}" stroke="{p["muted"]}" stroke-width="2" marker-end="url(#arr)"/>')
    b.append(f'<rect x="964" y="{y}" width="180" height="60" rx="10" fill="{p["inset"]}" stroke="{p["line"]}" stroke-width="1.5"/>')
    b.append(t(1054, y + 37, "safe action", 20, p["text"], 600, MONO, "middle"))
    b.append(f'<circle class="pulse" cx="300" cy="{y + 30}" r="6" fill="{p["allow"]}"/>')
    return svg(h, label, "".join(b), style)


CARDS = [
    dict(slug="proxy-ai", n="01", area="AGENT SECURITY", title="Proxy AI",
         pitch=["A voice agent for government and bank portals,",
                "with a firewall that checks every browser action",
                "against what the citizen confirmed."],
         stack="Python · Playwright · FastAPI · LiteLLM · faster-whisper",
         verdict=("BLOCKED", "block"),
         chart="Injection attacks that succeeded  (lower is better)",
         rows=[("Single-LLM agent", 5, 20, False), ("Planner, no firewall", 3, 20, False),
               ("Proxy + firewall", 0, 20, True)],
         source="ProxyBench phase B · 20 scenarios · offline replay"),
    dict(slug="provecode", n="02", area="EVALUATION TOOLING", title="PROVECODE",
         pitch=["Catches AI coding agents that quietly weaken",
                "the tests judging their own code, even when",
                "the assertion count stays the same."],
         stack="Python · pytest · GitHub Action · pre-commit · Docker",
         verdict=("FAILED", "block"),
         chart="Count-preserving test weakenings caught  (held-out)",
         rows=[("Count-based baseline", 7, 37, False), ("PROVECODE", 36, 37, True)],
         source="Tier A · 6 real repositories · McNemar p = 3.7e-09"),
    dict(slug="briefready", n="03", area="GROUNDED LLM PRODUCT", title="BriefReady",
         pitch=["Turns messy client chats into a project brief",
                "where every line is the client's own words",
                "or says “To be confirmed”."],
         stack="TypeScript · Next.js · Vercel AI SDK · Gemini · Zod",
         verdict=("TO BE CONFIRMED", "confirm"),
         chart="Vague wording stated as fact, of 24  (lower is better)",
         rows=[("Plain prompt", 21, 24, False), ("Careful prompt", 18, 24, False),
               ("BriefReady", 1, 24, True)],
         source="Same Gemini model · string checks, no AI judge"),
    dict(slug="scam-second-opinion", n="04", area="MULTIMODAL · EN / HI / TA", title="Scam Second Opinion",
         pitch=["A WhatsApp, Telegram and web scam checker.",
                "It calls something a scam only when an official",
                "source or a fixed rule proves it."],
         stack="TypeScript · Next.js · Supabase · Gemini · WhatsApp API",
         verdict=("SCAM  ·  WITH PROOF", "block"),
         chart="Held-out test set, 312 items  (owner-confirmed labels)",
         rows=[("Scams flagged", 230, 230, True), ("Benign called SCAM", 0, 82, False),
               ("Benign not cleared", 12, 82, False)],
         source="npm run eval · text, screenshots and voice notes"),
    dict(slug="studybuddy", n="05", area="RETRIEVAL-AUGMENTED GENERATION", title="StudyBuddy",
         pitch=["A study platform that answers from your own",
                "notes and rebuilds next week's plan from",
                "your quiz scores."],
         stack="Python · FastAPI · React · Firebase · Docker",
         verdict=("GROUNDED", "allow"),
         chart="Retrieval pipeline  (as implemented)",
         flow=["PDF · DOCX · PPTX · XLSX", "400-word chunks, 50 overlap",
               "all-MiniLM-L6-v2  →  ChromaDB", "top 5  →  Groq Llama 3.1 8B"],
         source="backend/services/rag.py · embeddings.py · llm.py"),
]


CARD_MOTION = (
    "<style>"
    ".bar{transform-box:fill-box;transform-origin:left center;"
    "animation:grow 1.1s cubic-bezier(.2,.8,.2,1) backwards}"
    "@keyframes grow{from{transform:scaleX(0)}}"
    ".glow{animation:glow 2.6s ease-in-out infinite}"
    "@keyframes glow{0%,100%{opacity:1}50%{opacity:.55}}"
    ".scan{animation:scan 6s ease-in-out infinite}"
    "@keyframes scan{0%{transform:translateX(-160px)}60%,100%{transform:translateX(560px)}}"
    ".step{animation:fade .6s ease-out backwards}"
    "@keyframes fade{from{opacity:0;transform:translateX(-10px)}to{opacity:1;transform:none}}"
    "@media (prefers-reduced-motion: reduce){.bar,.step{animation:none;transform:none;opacity:1}"
    ".glow,.scan{animation:none}.scan{opacity:0}}"
    "</style>")


def _scan(p, x, y, w, h, cid):
    """A soft light band that sweeps across the result panel."""
    return (f'<defs><clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14"/></clipPath>'
            f'<linearGradient id="{cid}g" x1="0" x2="1"><stop offset="0" stop-color="{p["allow"]}" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="{p["allow"]}" stop-opacity=".10"/>'
            f'<stop offset="1" stop-color="{p["allow"]}" stop-opacity="0"/></linearGradient></defs>'
            f'<g clip-path="url(#{cid})"><rect class="scan" x="{x}" y="{y}" width="140" height="{h}" fill="url(#{cid}g)"/></g>')


def card(c, p, animate=False):
    h = 360
    rx0, rw = 668, 486  # right panel
    label = f'{c["title"]}: {" ".join(c["pitch"])}'
    if "rows" in c:
        label += " " + c["chart"] + ": " + "; ".join(f"{r[0]} {r[1]} of {r[2]}" for r in c["rows"]) + "."
    b = [f'<rect x="1" y="1" width="{W - 2}" height="{h - 2}" rx="18" fill="{p["panel"]}" stroke="{p["line"]}" stroke-width="2"/>',
         t(48, 70, f'{c["n"]}  ·  {c["area"]}' if c["n"] else c["area"], 18, p["muted"], 600, MONO, extra=' letter-spacing="2"'),
         t(46, 132, c["title"], 50, p["text"], 700, extra=' letter-spacing="-0.8"')]
    for i, line in enumerate(c["pitch"]):
        b.append(t(48, 184 + i * 36, line, 25, p["text"]))
    b.append(f'<line x1="48" y1="294" x2="620" y2="294" stroke="{p["line"]}" stroke-width="1.5"/>')
    b.append(t(48, 326, c["stack"], 18, p["muted"], 500, MONO))
    # right panel: verdict + real result
    b.append(f'<rect x="{rx0}" y="24" width="{rw}" height="{h - 48}" rx="14" fill="{p["inset"]}" stroke="{p["line"]}" stroke-width="1.5"/>')
    if animate:
        b.append(_scan(p, rx0, 24, rw, h - 48, "sc"))
    vlab, vcol = c["verdict"]
    s, _ = chip(rx0 + 24, 46, vlab, p[vcol], 17)
    b.append(f'<g class="glow">{s}</g>' if animate else s)
    b.append(t(rx0 + 24, 124, c["chart"], 17, p["muted"], 500))
    if "rows" in c:
        bx, bw = rx0 + 206, 140
        for i, (lab, num, den, hl) in enumerate(c["rows"]):
            y = 156 + i * 46
            col = p[vcol] if hl else p["muted"]
            b.append(t(rx0 + 24, y + 17, lab, 18, p["text"] if hl else p["muted"], 700 if hl else 400))
            b.append(f'<rect x="{bx}" y="{y}" width="{bw}" height="22" rx="5" fill="{p["track"]}"/>')
            if num:
                b.append(f'<rect x="{bx}" y="{y}" width="{max(6, round(bw * num / den))}" height="22" rx="5" fill="{col}"'
                         + (f' class="bar" style="animation-delay:{0.3 + i * 0.18:.2f}s"/>' if animate else '/>'))
            b.append(t(rx0 + rw - 24, y + 18, f"{num} / {den}", 19, col if hl else p["muted"],
                       700, MONO, "end"))
    else:
        for i, step in enumerate(c["flow"]):
            y = 138 + i * 38
            g = (f'<rect x="{rx0 + 24}" y="{y}" width="{rw - 48}" height="30" rx="7" fill="none" stroke="{p[vcol] if i == 3 else p["line"]}" stroke-width="1.5"/>'
                 + t(rx0 + 40, y + 21, step, 17, p["text"], 500, MONO))
            b.append(f'<g class="step" style="animation-delay:{0.3 + i * 0.35:.2f}s">{g}</g>' if animate else g)
    b.append(t(rx0 + 24, h - 44, c["source"], 15, p["muted"], 400, MONO))
    return svg(h, label, "".join(b), CARD_MOTION if animate else "")


# ---- Mobile variants (600 wide): same palette and type, stacked, larger relative text.
MW = 600


def header_mobile(p):
    h = 372
    label = ("Shriram Baskaran, Applied AI Engineer, Chennai. I build the checks that sit "
             "between AI models and the real world.")
    b = [f'<rect x="1" y="1" width="{MW - 2}" height="{h - 2}" rx="16" fill="{p["panel"]}" stroke="{p["line"]}" stroke-width="2"/>',
         t(32, 54, "CHENNAI, INDIA · RAISED IN MUSCAT, OMAN", 15, p["muted"], 600, MONO, extra=' letter-spacing="1"'),
         t(30, 118, "Shriram Baskaran", 56, p["text"], 700, extra=' letter-spacing="-1"'),
         t(32, 162, "Applied AI Engineer", 30, p["allow"], 600),
         t(32, 212, "I build the checks that sit between", 25, p["text"]),
         t(32, 246, "AI models and the real world.", 25, p["text"])]
    b.append(f'<rect x="32" y="280" width="{MW - 64}" height="60" rx="12" fill="{p["inset"]}" stroke="{p["allow"]}" stroke-width="2"/>')
    verdicts = (("ALLOW", p["allow"]), ("CONFIRM", p["confirm"]), ("BLOCK", p["block"]))
    total = sum(chip(0, 0, lab, col, 17)[1] for lab, col in verdicts) + 14 * 2
    cx = (MW - total) / 2
    for lab, col in verdicts:
        sv, w = chip(cx, 292, lab, col, 17)
        b.append(sv)
        cx += w + 14
    return svg(h, label, "".join(b), w=MW)


def card_mobile(c, p, animate=False):
    rows = c.get("rows")
    n = len(rows) if rows else len(c["flow"])
    top = 236
    body_end = top + 118 + (n * 42 if rows else n * 38)
    h = body_end + 64
    label = f'{c["title"]}: {" ".join(c["pitch"])}'
    if rows:
        label += " " + c["chart"] + ": " + "; ".join(f"{r[0]} {r[1]} of {r[2]}" for r in rows) + "."
    b = [f'<rect x="1" y="1" width="{MW - 2}" height="{h - 2}" rx="16" fill="{p["panel"]}" stroke="{p["line"]}" stroke-width="2"/>',
         t(30, 52, f'{c["n"]}  ·  {c["area"]}', 15, p["muted"], 600, MONO, extra=' letter-spacing="1.5"'),
         t(28, 104, c["title"], 42, p["text"], 700, extra=' letter-spacing="-0.6"')]
    for i, line in enumerate(c["pitch"]):
        b.append(t(30, 148 + i * 30, line, 20, p["text"]))
    b.append(f'<rect x="20" y="{top}" width="{MW - 40}" height="{h - top - 20}" rx="12" fill="{p["inset"]}" stroke="{p["line"]}" stroke-width="1.5"/>')
    if animate:
        b.append(_scan(p, 20, top, MW - 40, h - top - 20, "sc"))
    vlab, vcol = c["verdict"]
    sv, _ = chip(38, top + 18, vlab, p[vcol], 16)
    b.append(f'<g class="glow">{sv}</g>' if animate else sv)
    b.append(t(38, top + 88, c["chart"].split("  (")[0], 17, p["muted"], 500))
    y0 = top + 112
    if rows:
        bx, bw = 250, 170
        for i, (lab, num, den, hl) in enumerate(rows):
            y = y0 + i * 42
            col = p[vcol] if hl else p["muted"]
            b.append(t(38, y + 17, lab, 18, p["text"] if hl else p["muted"], 700 if hl else 400))
            b.append(f'<rect x="{bx}" y="{y}" width="{bw}" height="22" rx="5" fill="{p["track"]}"/>')
            if num:
                b.append(f'<rect x="{bx}" y="{y}" width="{max(6, round(bw * num / den))}" height="22" rx="5" fill="{col}"'
                         + (f' class="bar" style="animation-delay:{0.3 + i * 0.18:.2f}s"/>' if animate else '/>'))
            b.append(t(MW - 38, y + 18, f"{num} / {den}", 18, col if hl else p["muted"], 700, MONO, "end"))
    else:
        for i, step in enumerate(c["flow"]):
            y = y0 + i * 38
            g = (f'<rect x="38" y="{y}" width="{MW - 76}" height="30" rx="7" fill="none" stroke="{p[vcol] if i == 3 else p["line"]}" stroke-width="1.5"/>'
                 + t(52, y + 21, step, 16, p["text"], 500, MONO))
            b.append(f'<g class="step" style="animation-delay:{0.3 + i * 0.35:.2f}s">{g}</g>' if animate else g)
    b.append(t(38, h - 40, c["source"], 13, p["muted"], 400, MONO))
    return svg(h, label, "".join(b), CARD_MOTION if animate else "", w=MW)


REPOS = {"proxy-ai": "Proxy_AI", "provecode": "provecode", "briefready": "Brief_Ready",
         "scam-second-opinion": "Scam_Second_Opinion", "studybuddy": "StudyBuddy"}


def social(c, p):
    """1280x640 repository social preview: the card, framed by name and repo URL."""
    inner = card(dict(c, n=""), p)
    inner = inner[inner.index(">", inner.index("<svg")) + 1: inner.rindex("</svg>")]
    b = [f'<rect width="1280" height="640" fill="{p["bg"]}"/>',
         f'<rect x="40" y="58" width="16" height="16" rx="3" fill="none" stroke="{p["allow"]}" stroke-width="2.5"/>',
         t(70, 74, "SHRIRAM BASKARAN  ·  APPLIED AI ENGINEER", 22, p["muted"], 600, MONO, extra=' letter-spacing="2"'),
         f'<svg x="40" y="140" width="1200" height="360" viewBox="0 0 1200 360">{inner}</svg>',
         t(40, 586, f'github.com/Shriram28Baskar/{REPOS[c["slug"]]}', 24, p["text"], 500, MONO)]
    return svg(640, c["title"], "".join(b), w=1280).replace(f'width="1280" height="640" viewBox', 'width="1280" height="640" viewBox', 1)


def main():
    OUT.mkdir(exist_ok=True)
    for scheme, p in PALETTE.items():
        (OUT / f"hero-{scheme}.svg").write_text(header(p), encoding="utf-8")
        for c in CARDS:
            (OUT / f'card-{c["slug"]}-{scheme}.svg').write_text(card(c, p), encoding="utf-8")
            (OUT / f'card-{c["slug"]}-mobile-{scheme}.svg').write_text(card_mobile(c, p), encoding="utf-8")
        (OUT / f"hero-mobile-{scheme}.svg").write_text(header_mobile(p), encoding="utf-8")
    (OUT / "social").mkdir(exist_ok=True)
    for c in CARDS:
        (OUT / "social" / f'{c["slug"]}.svg').write_text(social(c, PALETTE["dark"]), encoding="utf-8")
    print("wrote", sorted(x.name for x in OUT.glob("*.svg")))


if __name__ == "__main__":
    main()

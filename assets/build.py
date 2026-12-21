"""Generate the profile's SVG assets (banner, numbers strip, project cards) in light and dark.

Run: python3 assets/build.py
GitHub strips CSS from READMEs, so every visual lives in these SVG files.
"""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).parent
SANS = "-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

THEMES = {
    "dark": dict(bg="#0d1117", panel="#161b22", border="#30363d", fg="#f0f6fc", text="#c9d1d9", muted="#8b949e", chip="#21262d"),
    "light": dict(bg="#ffffff", panel="#f6f8fa", border="#d0d7de", fg="#1f2328", text="#424a53", muted="#656d76", chip="#eaeef2"),
}
ACCENT = {"ai": "#14b8a6", "platform": "#8b5cf6", "chain": "#f59e0b", "play": "#ec4899"}
LANG = {"Python": "#3572A5", "TypeScript": "#3178c6", "C": "#555555", "Rust": "#dea584", "Swift": "#F05138"}


def t(x, y, s, size, fill, weight=400, family=SANS, anchor="start"):
    return (f'<text x="{x}" y="{y}" fill="{fill}" font-family="{family}" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(s)}</text>')


def chips(x, y, labels, th, color, size=12, pad=10, gap=8, height=24):
    out = []
    for label in labels:
        w = int(len(label) * size * 0.6) + pad * 2
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{height}" rx="{height // 2}" fill="{th["chip"]}"/>')
        out.append(t(x + pad, y + height * 0.68, label, size, color, 600))
        x += w + gap
    return out


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(title, {chr(34): "&quot;"})}">\n' + "\n".join(body) + "\n</svg>\n")


def banner(th):
    b = [f'<rect width="1000" height="240" rx="16" fill="{th["bg"]}" stroke="{th["border"]}"/>',
         f'<rect x="0" y="0" width="10" height="240" rx="5" fill="{ACCENT["ai"]}"/>',
         t(48, 92, "Alexandre Melo", 48, th["fg"], 800),
         t(48, 130, "Head of AI · Forward Deployed Engineer", 20, th["text"], 500),
         t(48, 156, "Florianópolis · shipping since 2008 · blockchain since 2020 · AI since 2022", 14, th["muted"])]
    x = 48
    for label, kind in [("AI agents in production", "ai"), ("payments", "platform"), ("on-chain security", "chain")]:
        b += chips(x, 182, [label], th, ACCENT[kind], 13)
        x += int(len(label) * 13 * 0.6) + 20 + 8
    # Right panel: the working method as a tiny terminal.
    b.append(f'<rect x="640" y="40" width="320" height="160" rx="10" fill="{th["panel"]}" stroke="{th["border"]}"/>')
    for i, c in enumerate(["#ff5f57", "#febc2e", "#28c840"]):
        b.append(f'<circle cx="{662 + i * 16}" cy="60" r="5" fill="{c}"/>')
    rows = [("facts", "come from tools"), ("quality", "comes from evals"), ("failures", "leave a paper trail")]
    for i, (k, v) in enumerate(rows):
        y = 104 + i * 30
        b.append(t(662, y, "$", 14, ACCENT["ai"], 700, MONO))
        b.append(t(680, y, k, 14, th["fg"], 700, MONO))
        b.append(t(680 + len(k) * 8.4 + 8, y, v, 14, th["muted"], 400, MONO))
    return svg(1000, 240, b, "Alexandre Melo, Head of AI and Forward Deployed Engineer")


NUMBERS = [("R$100k+", "card sales per day, agent-built"), ("1,438", "PR reviews by Iris' lineage"),
           ("6,120", "games in an offline museum"), ("18 yrs", "shipping production code")]


def numbers(th):
    b = [f'<rect width="1000" height="110" rx="12" fill="{th["panel"]}" stroke="{th["border"]}"/>']
    colors = [ACCENT["platform"], ACCENT["ai"], ACCENT["play"], ACCENT["chain"]]
    for i, ((n, label), c) in enumerate(zip(NUMBERS, colors)):
        cx = 125 + i * 250
        b.append(t(cx, 56, n, 32, c, 800, anchor="middle"))
        b.append(t(cx, 84, label, 13, th["muted"], 500, anchor="middle"))
        if i:
            b.append(f'<line x1="{cx - 125}" y1="28" x2="{cx - 125}" y2="82" stroke="{th["border"]}"/>')
    return svg(1000, 110, b, ", ".join(f"{n} {l}" for n, l in NUMBERS))


# Real output from Iris: Stage 0 on the diff, then validate_review_dict on four model answers.
IRIS_ROWS = [("says \"LGTM\" on this diff", "blocker", "#ef4444"),
             ("quotes a line the diff lacks", "fix · unproven", "#f59e0b"),
             ("quotes the added line exactly", "blocker", "#ef4444"),
             ("reads half, claims \"complete\"", "inconclusive", "#8b949e")]


def iris_demo(th):
    b = [f'<rect width="1000" height="300" rx="12" fill="{th["bg"]}" stroke="{th["border"]}"/>',
         f'<rect x="0" y="0" width="1000" height="6" rx="3" fill="{ACCENT["ai"]}"/>',
         t(32, 52, "Iris", 26, th["fg"], 800),
         t(92, 52, "the model proposes, Python decides", 18, th["muted"], 500),
         t(968, 50, "real output · no API key", 13, th["muted"], 500, anchor="end")]
    # Left: the diff and the Stage 0 finding.
    b.append(f'<rect x="32" y="76" width="450" height="196" rx="10" fill="{th["panel"]}" stroke="{th["border"]}"/>')
    b.append(t(52, 104, "app/client.py", 13, th["muted"], 600, MONO))
    for i, line in enumerate(["+ import requests", "+ r = requests.get(url, verify=False, timeout=5)"]):
        b.append(t(52, 134 + i * 24, line, 13, "#16a34a" if th is THEMES["light"] else "#3fb950", 500, MONO))
    b.append(f'<line x1="52" y1="184" x2="462" y2="184" stroke="{th["border"]}"/>')
    b.append(t(52, 210, "STAGE 0 · 0 LLM TOKENS", 11, ACCENT["ai"], 700, MONO))
    b += chips(52, 224, ["blocker"], th, "#ef4444", 12)
    b.append(t(136, 241, "TLS certificate verification disabled", 13, th["text"], 500))
    # Right: four model answers and the verdict Python derives.
    b.append(t(512, 100, "IF THE MODEL…", 11, th["muted"], 700, MONO))
    b.append(t(968, 100, "PYTHON RETURNS", 11, th["muted"], 700, MONO, "end"))
    for i, (said, verdict, color) in enumerate(IRIS_ROWS):
        y = 116 + i * 40
        b.append(f'<rect x="512" y="{y}" width="456" height="32" rx="8" fill="{th["panel"]}" stroke="{th["border"]}"/>')
        b.append(t(526, y + 21, said, 14, th["text"], 500))
        w = int(len(verdict) * 12 * 0.6) + 20
        b.append(f'<rect x="{956 - w}" y="{y + 5}" width="{w}" height="22" rx="11" fill="{th["chip"]}"/>')
        b.append(t(956 - w / 2, y + 20, verdict, 12, color, 700, anchor="middle"))
    return svg(1000, 300, b, "Iris: the model proposes, Python decides. " + "; ".join(
        f"if the model {s}, Python returns {v}" for s, v, _ in IRIS_ROWS))


# slug, title, kind, two lines of copy, highlight chips, languages
CARDS = [
    ("iris", "Iris", "ai", ["Self-hosted PR reviewer. The model proposes,", "Python checks the evidence and owns the verdict."],
     ["832 PRs", "36 repos", "MCP · GitHub App"], ["Python"]),
    ("curator-os", "Curator OS", "play", ["A $30 MIPS handheld with 169 MB RAM becomes", "an offline, bilingual video-game museum."],
     ["6,120 games", "C99", "EN / PT-BR"], ["C", "Python"]),
    ("comm-harness", "Comm Harness", "ai", ["Quiet pre-send check for Slack, Telegram and", "WhatsApp drafts. Silent when the draft is fine."],
     ["EN / PT-BR / ES", "macOS + Chrome", "local-first"], ["Swift"]),
    ("lighteye", "LightEye", "ai", ["Ask what's on TV now. Answers cite the probe", "that backs them, or say \"I don't know\"."],
     ["1,169 channels", "EPG", "live site"], ["TypeScript"]),
    ("replay", "Replay", "platform", ["Expense-policy simulator: replay 24 weeks of", "purchases before a new limit goes live."],
     ["USD · BRL · MXN", "live demo"], ["TypeScript"]),
    ("aria", "Aria", "ai", ["Portuguese music-store agent: PIX, freight, orders.", "Every price comes from a tool, never the model."],
     ["Pydantic AI", "guardrails", "evals"], ["Python"]),
    ("ethsight", "ethSight", "chain", ["Read-only Ethereum forensics CLI: wallets,", "approvals, value flows. Never signs, no keys."],
     ["forensics", "LLM explain mode"], ["TypeScript"]),
    ("foundervillage", "FounderVillage", "chain", ["Solana protocol for a founder community: earn", "an asset's tokens, share its rent on-chain."],
     ["Anchor", "Token-2022"], ["Rust", "TypeScript"]),
]


def card(th, title, kind, lines, highlights, langs):
    a = ACCENT[kind]
    b = [f'<rect x="0.5" y="0.5" width="479" height="199" rx="12" fill="{th["bg"]}" stroke="{th["border"]}"/>',
         f'<rect x="0.5" y="0.5" width="479" height="6" rx="3" fill="{a}"/>',
         t(24, 50, title, 22, th["fg"], 700),
         t(24, 82, lines[0], 14, th["text"]),
         t(24, 104, lines[1], 14, th["text"])]
    b += chips(24, 124, highlights, th, a)
    x = 24
    for lang in langs:
        b.append(f'<circle cx="{x + 6}" cy="176" r="6" fill="{LANG[lang]}"/>')
        b.append(t(x + 18, 181, lang, 13, th["muted"]))
        x += 18 + len(lang) * 8 + 18
    return svg(480, 200, b, f"{title}: {' '.join(lines)}")


def main():
    (OUT / "cards").mkdir(exist_ok=True)
    for name, th in THEMES.items():
        (OUT / f"banner-{name}.svg").write_text(banner(th))
        (OUT / f"numbers-{name}.svg").write_text(numbers(th))
        (OUT / f"iris-demo-{name}.svg").write_text(iris_demo(th))
        for slug, *rest in CARDS:
            (OUT / "cards" / f"{slug}-{name}.svg").write_text(card(th, *rest))


if __name__ == "__main__":
    main()

"""Generate the profile's SVG assets (banner, numbers strip, Iris demo) in light and dark.

Run: python3 assets/build.py
GitHub strips CSS from READMEs, so every visual lives in these SVG files.
Palette: neutrals plus one accent. Red and amber appear only as Iris verdicts.
"""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).parent
SANS = "-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

THEMES = {
    "dark": dict(bg="#0d1117", panel="#161b22", border="#30363d", fg="#f0f6fc", text="#c9d1d9", muted="#8b949e", chip="#21262d",
                 accent="#14b8a6", bad="#f85149", warn="#d29922"),
    "light": dict(bg="#ffffff", panel="#f6f8fa", border="#d0d7de", fg="#1f2328", text="#424a53", muted="#656d76", chip="#eaeef2",
                  accent="#0f766e", bad="#cf222e", warn="#7d4e00"),
}


def t(x, y, s, size, fill, weight=400, family=SANS, anchor="start"):
    return (f'<text x="{x}" y="{y}" fill="{fill}" font-family="{family}" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(s)}</text>')


def chips(x, y, labels, th, color, size=12, pad=10, gap=8, height=24):
    out = []
    for label in labels:
        w = int(len(label) * size * 0.6) + pad * 2
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{height}" rx="{height // 2}" fill="{th["chip"]}"/>')
        out.append(t(x + w / 2, y + height * 0.68, label, size, color, 600, anchor="middle"))
        x += w + gap
    return out


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(title, {chr(34): "&quot;"})}">\n' + "\n".join(body) + "\n</svg>\n")


def banner(th):
    b = [f'<rect width="1000" height="240" rx="16" fill="{th["bg"]}" stroke="{th["border"]}"/>',
         f'<rect x="0" y="0" width="10" height="240" rx="5" fill="{th["accent"]}"/>',
         t(48, 92, "Alexandre Melo", 48, th["fg"], 800),
         t(48, 130, "Head of AI · Forward Deployed Engineer", 20, th["text"], 500),
         t(48, 156, "Florianópolis · shipping since 2008 · blockchain since 2020 · AI since 2022", 14, th["muted"])]
    b += chips(48, 182, ["AI agents in production", "payments", "on-chain security"], th, th["text"], 13)
    # Right panel: the working method as a tiny terminal.
    b.append(f'<rect x="640" y="40" width="320" height="160" rx="10" fill="{th["panel"]}" stroke="{th["border"]}"/>')
    for i in range(3):
        b.append(f'<circle cx="{662 + i * 16}" cy="60" r="5" fill="{th["border"]}"/>')
    rows = [("facts", "come from tools"), ("quality", "comes from evals"), ("failures", "leave a paper trail")]
    for i, (k, v) in enumerate(rows):
        y = 104 + i * 30
        b.append(t(662, y, "$", 14, th["accent"], 700, MONO))
        b.append(t(680, y, k, 14, th["fg"], 700, MONO))
        b.append(t(680 + len(k) * 8.4 + 8, y, v, 14, th["muted"], 400, MONO))
    return svg(1000, 240, b, "Alexandre Melo, Head of AI and Forward Deployed Engineer")


NUMBERS = [("R$100k+", "card sales per day, agent-built"), ("1,438", "PR reviews by Iris' lineage"),
           ("6,120", "games in an offline museum"), ("18 yrs", "shipping production code")]


def numbers(th):
    b = [f'<rect width="1000" height="110" rx="12" fill="{th["panel"]}" stroke="{th["border"]}"/>']
    for i, (n, label) in enumerate(NUMBERS):
        cx = 125 + i * 250
        b.append(t(cx, 56, n, 32, th["fg"], 800, anchor="middle"))
        b.append(t(cx, 84, label, 13, th["muted"], 500, anchor="middle"))
        if i:
            b.append(f'<line x1="{cx - 125}" y1="28" x2="{cx - 125}" y2="82" stroke="{th["border"]}"/>')
    return svg(1000, 110, b, ", ".join(f"{n} {l}" for n, l in NUMBERS))


# Real output from Iris: Stage 0 on the diff, then validate_review_dict on four model answers.
IRIS_ROWS = [("says \"LGTM\" on this diff", "blocker", "bad"),
             ("quotes a line the diff lacks", "fix · unproven", "warn"),
             ("quotes the added line exactly", "blocker", "bad"),
             ("reads half, claims \"complete\"", "inconclusive", "muted")]


def iris_demo(th):
    b = [f'<rect width="1000" height="300" rx="12" fill="{th["bg"]}" stroke="{th["border"]}"/>',
         t(32, 52, "Iris", 26, th["fg"], 800),
         t(92, 52, "the model proposes, Python decides", 18, th["muted"], 500),
         t(968, 50, "real output · no API key", 13, th["muted"], 500, anchor="end")]
    # Left: the diff and the Stage 0 finding.
    b.append(f'<rect x="32" y="76" width="450" height="196" rx="10" fill="{th["panel"]}" stroke="{th["border"]}"/>')
    b.append(t(52, 104, "app/client.py", 13, th["muted"], 600, MONO))
    for i, line in enumerate(["+ import requests", "+ r = requests.get(url, verify=False, timeout=5)"]):
        b.append(t(52, 134 + i * 24, line, 13, th["text"], 500, MONO))
    b.append(f'<line x1="52" y1="184" x2="462" y2="184" stroke="{th["border"]}"/>')
    b.append(t(52, 210, "STAGE 0 · 0 LLM TOKENS", 11, th["accent"], 700, MONO))
    b += chips(52, 224, ["blocker"], th, th["bad"], 12)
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
        b.append(t(956 - w / 2, y + 20, verdict, 12, th[color], 700, anchor="middle"))
    return svg(1000, 300, b, "Iris: the model proposes, Python decides. " + "; ".join(
        f"if the model {s}, Python returns {v}" for s, v, _ in IRIS_ROWS))


def main():
    for name, th in THEMES.items():
        (OUT / f"banner-{name}.svg").write_text(banner(th))
        (OUT / f"numbers-{name}.svg").write_text(numbers(th))
        (OUT / f"iris-demo-{name}.svg").write_text(iris_demo(th))


if __name__ == "__main__":
    main()

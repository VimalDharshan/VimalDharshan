"""Render assets/header-light.svg and assets/header-dark.svg. Static: run after editing the text."""

import os

ASSETS = os.path.join(os.path.dirname(__file__), "..", "assets")
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"

THEMES = {
    "light": {"text": "#1f2328", "muted": "#59636e", "faint": "#d1d9e0", "accent": "#c2410c", "box": "#f6f8fa"},
    "dark": {"text": "#f0f6fc", "muted": "#9198a1", "faint": "#3d444d", "accent": "#f0883e", "box": "#151b23"},
}

NAME = "Vimal Dharshan N"
ROLE = "AI DATA ENGINEER"
LINE = "I build the data and retrieval systems behind AI products, and measure whether they work."
STAGES = ["ingest", "index", "retrieve", "answer", "evaluate"]


def render(c):
    W, H = 880, 250
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
         f'aria-label="{NAME}, AI Data Engineer. {LINE}">']
    o.append(f'<rect x="0" y="6" width="4" height="98" fill="{c["accent"]}"/>')
    o.append(f'<text x="26" y="30" font-family="{MONO}" font-size="13" letter-spacing="2.5" fill="{c["accent"]}">{ROLE}</text>')
    o.append(f'<text x="24" y="80" font-family="{SANS}" font-size="48" font-weight="600" letter-spacing="-1" fill="{c["text"]}">{NAME}</text>')
    o.append(f'<text x="26" y="112" font-family="{SANS}" font-size="18" fill="{c["muted"]}">{LINE}</text>')

    # the pipeline I work on, end to end
    y, h, gap = 168, 44, 26
    bw = (W - gap * (len(STAGES) - 1)) / len(STAGES)
    for i, s in enumerate(STAGES):
        x = i * (bw + gap)
        last = i == len(STAGES) - 1
        stroke = c["accent"] if last else c["faint"]
        fill = c["text"] if not last else c["accent"]
        o.append(f'<rect x="{x + .5:.1f}" y="{y + .5}" width="{bw - 1:.1f}" height="{h - 1}" rx="8" fill="{c["box"]}" stroke="{stroke}"/>')
        o.append(f'<text x="{x + bw / 2:.1f}" y="{y + 28}" text-anchor="middle" font-family="{MONO}" font-size="14" fill="{fill}">{s}</text>')
        if not last:
            ax = x + bw + 5
            o.append(f'<path d="M{ax:.1f} {y + h / 2} h{gap - 12} m-5 -4 l5 4 l-5 4" fill="none" stroke="{c["muted"]}" stroke-width="1.5"/>')
    o.append(f'<text x="0" y="{y - 14}" font-family="{MONO}" font-size="12" letter-spacing="1.5" fill="{c["muted"]}">WHAT I WORK ON, END TO END</text>')
    o.append("</svg>")
    return "\n".join(o)


def main():
    os.makedirs(ASSETS, exist_ok=True)
    for name, colors in THEMES.items():
        path = os.path.join(ASSETS, f"header-{name}.svg")
        with open(path, "w", encoding="utf-8") as f:
            f.write(render(colors))
        print(f"wrote {path}")


if __name__ == "__main__":
    main()

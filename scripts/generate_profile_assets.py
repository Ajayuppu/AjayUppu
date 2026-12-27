#!/usr/bin/env python3
"""Generate theme-aware SVG assets for the GitHub profile README."""

from __future__ import annotations

import base64
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
FONT_DIR = Path("/usr/share/fonts/truetype/macos")
SUBSET_DIR = Path("/tmp/profile-font-subsets")

# Characters used across the SVG artwork.
GLYPHS = (
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
    "0123456789"
    " .,:;·•—–-+/&()#'\"!?@"
    "áéíóúÁÉÍÓÚ"
)

THEMES = {
    "dark": {
        "bg0": "#070b14",
        "bg1": "#0d1526",
        "bg2": "#12203a",
        "panel": "#10192c",
        "ink": "#f4f7fb",
        "muted": "#9fb0c7",
        "faint": "#6d7f99",
        "line": "#24344f",
        "grid": "#1b2a44",
        "amber": "#ffb020",
        "amber_soft": "#ff9900",
        "cyan": "#3ee0f0",
        "cyan_soft": "#22d3ee",
        "chip_bg": "#16233a",
        "chip_stroke": "#2b4063",
        "glow_amber": "#ff9900",
        "glow_cyan": "#22d3ee",
        "card": "#0f1a2e",
        "card_stroke": "#2a3d5c",
        "wave": "#0b1424",
        "footer_ink": "#e8eef8",
    },
    "light": {
        "bg0": "#f7f9fc",
        "bg1": "#eef3f9",
        "bg2": "#e4edf7",
        "panel": "#ffffff",
        "ink": "#0f172a",
        "muted": "#475569",
        "faint": "#64748b",
        "line": "#d5deea",
        "grid": "#d7e1ee",
        "amber": "#c2410c",
        "amber_soft": "#ea580c",
        "cyan": "#0e7490",
        "cyan_soft": "#0891b2",
        "chip_bg": "#ffffff",
        "chip_stroke": "#c9d6e8",
        "glow_amber": "#fb923c",
        "glow_cyan": "#22d3ee",
        "card": "#ffffff",
        "card_stroke": "#d5deea",
        "wave": "#e8eef6",
        "footer_ink": "#0f172a",
    },
}


def subset_font(weight_file: str, out_name: str) -> Path:
    SUBSET_DIR.mkdir(parents=True, exist_ok=True)
    src = FONT_DIR / weight_file
    dest = SUBSET_DIR / out_name
    subprocess.check_call(
        [
            str(Path.home() / ".local/bin/pyftsubset"),
            str(src),
            f"--text={GLYPHS}",
            "--layout-features=*",
            "--flavor=woff2",
            f"--output-file={dest}",
        ]
    )
    return dest


def font_face_css() -> str:
    faces = [
        ("InterProfile", "Inter-Regular.ttf", "inter-regular.woff2", 400),
        ("InterProfile", "Inter-Medium.ttf", "inter-medium.woff2", 500),
        ("InterProfile", "Inter-SemiBold.ttf", "inter-semibold.woff2", 600),
        ("InterProfile", "Inter-Bold.ttf", "inter-bold.woff2", 700),
    ]
    chunks = []
    for family, src, out, weight in faces:
        path = subset_font(src, out)
        b64 = base64.b64encode(path.read_bytes()).decode("ascii")
        chunks.append(
            "@font-face{"
            f"font-family:'{family}';"
            f"src:url('data:font/woff2;base64,{b64}') format('woff2');"
            f"font-weight:{weight};font-style:normal;"
            "}"
        )
    return "".join(chunks)


FONT_CSS = None


def css(theme: dict) -> str:
    global FONT_CSS
    if FONT_CSS is None:
        FONT_CSS = font_face_css()
    return f"""
    {FONT_CSS}
    text {{ font-family: 'InterProfile', 'Segoe UI', Helvetica, Arial, sans-serif; }}
    .pulse {{ animation: pulse 3.4s ease-in-out infinite; }}
    .pulse-slow {{ animation: pulse 4.6s ease-in-out infinite; }}
    .flow {{ stroke-dasharray: 5 11; animation: dash 9s linear infinite; }}
    .sheen {{ animation: sheen 7s ease-in-out infinite; }}
    @keyframes pulse {{
      0%, 100% {{ opacity: 0.28; }}
      50% {{ opacity: 1; }}
    }}
    @keyframes dash {{
      to {{ stroke-dashoffset: -64; }}
    }}
    @keyframes sheen {{
      0%, 100% {{ opacity: 0.18; }}
      50% {{ opacity: 0.42; }}
    }}
    """


def neural_motif(theme: dict, ox: float, oy: float) -> str:
    nodes = [
        (40, 78, 5.5, "cyan"),
        (118, 42, 4.5, "amber"),
        (168, 96, 6.5, "cyan"),
        (92, 138, 4.0, "amber"),
        (210, 58, 4.0, "cyan"),
        (236, 128, 5.0, "amber"),
        (148, 176, 4.5, "cyan"),
        (54, 168, 3.5, "amber"),
        (198, 188, 3.5, "cyan"),
        (268, 86, 3.5, "amber"),
    ]
    edges = [
        (0, 1), (1, 2), (0, 3), (3, 2), (2, 4), (4, 5),
        (2, 6), (3, 6), (3, 7), (6, 8), (5, 8), (4, 9), (5, 9), (1, 4),
    ]
    parts = [
        f'<g transform="translate({ox},{oy})">',
        # Soft cloud silhouette
        f'<g transform="translate(-8,-6) scale(1.12)">',
        f'<path d="M78 118c0-28 22-50 50-50 10 0 20 3 28 8 8-22 30-38 56-38 32 0 58 24 62 54 22 4 38 22 38 44 0 26-22 46-48 46H86c-28 0-50-20-50-46 0-10 4-18 10-24 8-4 20-2 32 6z" '
        f'fill="none" stroke="{theme["cyan"]}" stroke-opacity="0.28" stroke-width="1.6"/>',
        f'<ellipse cx="168" cy="118" rx="118" ry="78" fill="{theme["cyan"]}" fill-opacity="0.04"/>',
    ]
    for i, j in edges:
        x1, y1, *_ = nodes[i]
        x2, y2, *_ = nodes[j]
        parts.append(
            f'<line class="flow" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
            f'stroke="{theme["cyan_soft"]}" stroke-opacity="0.55" stroke-width="1.2"/>'
        )
    for idx, (x, y, r, color) in enumerate(nodes):
        fill = theme["amber"] if color == "amber" else theme["cyan"]
        cls = "pulse" if idx % 2 == 0 else "pulse-slow"
        parts.append(
            f'<circle class="{cls}" cx="{x}" cy="{y}" r="{r + 5}" fill="{fill}" fill-opacity="0.16"/>'
        )
        parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>')
    parts.append("</g>")
    parts.append("</g>")
    return "\n".join(parts)


def chip(theme: dict, x: float, y: float, label: str, width: float) -> str:
    return f"""
    <g transform="translate({x},{y})">
      <rect width="{width}" height="30" rx="15" fill="{theme["chip_bg"]}" stroke="{theme["chip_stroke"]}"/>
      <text x="{width / 2}" y="20" text-anchor="middle" fill="{theme["ink"]}" font-size="12.5" font-weight="500">{label}</text>
    </g>
    """


def hero_svg(mode: str) -> str:
    t = THEMES[mode]
    chips = [
        (56, "AWS Community Builder", 188),
        (256, "re:Invent 2025 &amp; 2026", 188),
        (456, "Founder, CloudAndhra", 178),
        (646, "Atlanta, GA", 112),
    ]
    chip_markup = "\n".join(chip(t, x, 292, label, w) for x, label, w in chips)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="360" viewBox="0 0 1280 360" role="img" aria-label="Ajay Uppu, Cloud and AI/ML Engineer">
  <defs>
    <style><![CDATA[{css(t)}]]></style>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t["bg0"]}"/>
      <stop offset="55%" stop-color="{t["bg1"]}"/>
      <stop offset="100%" stop-color="{t["bg2"]}"/>
    </linearGradient>
    <radialGradient id="glowAmber" cx="86%" cy="18%" r="42%">
      <stop offset="0%" stop-color="{t["glow_amber"]}" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="{t["glow_amber"]}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowCyan" cx="12%" cy="88%" r="46%">
      <stop offset="0%" stop-color="{t["glow_cyan"]}" stop-opacity="0.20"/>
      <stop offset="100%" stop-color="{t["glow_cyan"]}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t["amber"]}"/>
      <stop offset="100%" stop-color="{t["cyan"]}"/>
    </linearGradient>
    <pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse">
      <path d="M28 0H0V28" fill="none" stroke="{t["grid"]}" stroke-width="1"/>
    </pattern>
    <clipPath id="frame">
      <rect width="1280" height="360" rx="18"/>
    </clipPath>
  </defs>
  <g clip-path="url(#frame)">
    <rect width="1280" height="360" fill="url(#bg)"/>
    <rect width="1280" height="360" fill="url(#grid)" opacity="0.55"/>
    <rect class="sheen" width="1280" height="360" fill="url(#glowAmber)"/>
    <rect width="1280" height="360" fill="url(#glowCyan)"/>
    <rect x="0.75" y="0.75" width="1278.5" height="358.5" rx="17.5" fill="none" stroke="{t["line"]}" stroke-width="1.5"/>

    <text x="56" y="62" fill="{t["cyan"]}" font-size="13" font-weight="600" letter-spacing="2.4">CLOUD  ·  GENERATIVE AI  ·  AWS</text>
    <text x="56" y="138" fill="{t["ink"]}" font-size="58" font-weight="700" letter-spacing="-1.2">Ajay Uppu</text>
    <rect x="56" y="156" width="168" height="4" rx="2" fill="url(#accent)"/>
    <text x="56" y="198" fill="{t["ink"]}" font-size="24" font-weight="600">Cloud &amp; AI/ML Engineer</text>
    <text x="56" y="232" fill="{t["muted"]}" font-size="16" font-weight="500">AWS Solutions Architect  ·  Generative AI  ·  Voice &amp; RAG systems</text>
    <text x="56" y="258" fill="{t["faint"]}" font-size="14" font-weight="500">MS Data Science &amp; Analytics, Georgia State University</text>
    {chip_markup}
    {neural_motif(t, 910, 48)}
  </g>
</svg>
"""


def focus_svg(mode: str) -> str:
    t = THEMES[mode]
    cards = [
        ("01", "Generative AI", "RAG, Bedrock, SageMaker, and production LLM systems."),
        ("02", "Voice &amp; agents", "Conversational AI, latency, and multilingual voice on AWS."),
        ("03", "Cloud architecture", "Serverless pipelines, release gates, and observable platforms."),
    ]
    card_markup = []
    for i, (num, title, body) in enumerate(cards):
        x = 16 + i * 416
        accent = t["amber"] if i != 1 else t["cyan"]
        card_markup.append(
            f"""
      <g transform="translate({x},16)">
        <rect width="400" height="118" rx="14" fill="{t["card"]}" stroke="{t["card_stroke"]}"/>
        <rect x="18" y="16" width="36" height="3" rx="1.5" fill="{accent}"/>
        <text x="24" y="42" fill="{t["cyan"]}" font-size="12" font-weight="600" letter-spacing="1.6">{num}</text>
        <text x="24" y="70" fill="{t["ink"]}" font-size="20" font-weight="600">{title}</text>
        <text x="24" y="96" fill="{t["muted"]}" font-size="13.5" font-weight="500">{body}</text>
      </g>
            """
        )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="150" viewBox="0 0 1280 150" role="img" aria-label="Focus areas">
  <defs>
    <style><![CDATA[{css(t)}]]></style>
  </defs>
  <rect width="1280" height="150" fill="none"/>
  {''.join(card_markup)}
</svg>
"""


def credentials_svg(mode: str) -> str:
    t = THEMES[mode]
    items = [
        "GenAI Developer Pro",
        "ML Engineer Associate",
        "DevOps Engineer Pro",
        "Solutions Architect Associate",
        "Community Builder",
    ]
    widths = [188, 196, 188, 248, 168]
    total = sum(widths) + 12 * (len(widths) - 1)
    x = (1280 - total) / 2
    chips = []
    for label, w in zip(items, widths):
        chips.append(
            f"""
      <g transform="translate({x},8)">
        <rect width="{w}" height="36" rx="18" fill="{t["chip_bg"]}" stroke="{t["chip_stroke"]}"/>
        <circle cx="18" cy="18" r="4" fill="{t["amber"]}"/>
        <text x="32" y="23" fill="{t["ink"]}" font-size="12.5" font-weight="600">{label}</text>
      </g>
            """
        )
        x += w + 12
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="52" viewBox="0 0 1280 52" role="img" aria-label="AWS certifications and community">
  <defs>
    <style><![CDATA[{css(t)}]]></style>
  </defs>
  {''.join(chips)}
</svg>
"""


def footer_svg(mode: str) -> str:
    t = THEMES[mode]
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="148" viewBox="0 0 1280 148" role="img" aria-label="Footer">
  <defs>
    <style><![CDATA[{css(t)}]]></style>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t["bg0"]}"/>
      <stop offset="100%" stop-color="{t["bg2"]}"/>
    </linearGradient>
    <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t["amber"]}"/>
      <stop offset="100%" stop-color="{t["cyan"]}"/>
    </linearGradient>
    <clipPath id="frame">
      <rect width="1280" height="148" rx="16"/>
    </clipPath>
  </defs>
  <g clip-path="url(#frame)">
    <rect width="1280" height="148" fill="url(#bg)"/>
    <path d="M0 112 C 180 90, 340 132, 540 108 C 760 84, 940 128, 1280 100 L 1280 148 L 0 148 Z" fill="{t["wave"]}" opacity="0.95"/>
    <path class="flow" d="M0 106 C 180 84, 340 126, 540 102 C 760 78, 940 122, 1280 94" fill="none" stroke="url(#accent)" stroke-width="2"/>
    <text x="640" y="50" text-anchor="middle" fill="{t["footer_ink"]}" font-size="18" font-weight="600">Building production AI on AWS</text>
    <text x="640" y="76" text-anchor="middle" fill="{t["ink"]}" font-size="14" font-weight="500">Atlanta  ·  CloudAndhra  ·  github.com/Ajayuppu</text>
    <rect x="0.75" y="0.75" width="1278.5" height="146.5" rx="15.5" fill="none" stroke="{t["line"]}" stroke-width="1.5"/>
  </g>
</svg>
"""


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    writers = {
        "hero": hero_svg,
        "focus": focus_svg,
        "credentials": credentials_svg,
        "footer": footer_svg,
    }
    for name, fn in writers.items():
        for mode in ("dark", "light"):
            path = ASSETS / f"{name}-{mode}.svg"
            path.write_text(fn(mode), encoding="utf-8")
            print(f"wrote {path.relative_to(ROOT)} ({path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()

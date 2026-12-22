#!/usr/bin/env python3
"""Generate Obsidian Precision animated SVG assets (dark + light pairs) for maddeladineshkumar's GitHub profile."""

from pathlib import Path
import math

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)


def theme_tokens(mode: str) -> dict:
    if mode == "dark":
        return {
            "bg_top": "#0A0812",
            "bg_bot": "#07060C",
            "surface": "#100D1B",
            "surface_alt": "#141022",
            "border": "#221D35",
            "border_soft": "#1A1629",
            "dot": "#2D2745",
            "dot_op": "0.55",
            "text_1": "#F5F3FA",
            "text_2": "#9E97B3",
            "text_3": "#6D6682",
            "violet": "#A855F7",
            "violet_soft": "#C084FC",
            "violet_bg": "rgba(168,85,247,0.12)",
            "violet_border": "rgba(192,132,252,0.28)",
            "cyan": "#38BDF8",
            "cyan_bg": "rgba(56,189,248,0.11)",
            "emerald": "#34D399",
            "emerald_bg": "rgba(52,211,153,0.12)",
            "emerald_border": "rgba(52,211,153,0.32)",
            "amber": "#FBBF24",
            "glint_a": "#C084FC",
            "glint_b": "#38BDF8",
            "glint_c": "#34D399",
            "ambient_1_op": "0.17",
            "ambient_2_op": "0.11",
            "ring_stroke": "#2E2748",
            "ring_accent": "#7C3AED",
            "tile_bg": "#110E1D",
            "tile_border": "#241E38",
            "grid_line": "#1A152B",
            "mono_icon": "#E4E0F2",
            "shadow_op": "0.35",
        }
    return {
        "bg_top": "#FFFFFF",
        "bg_bot": "#F7F5FC",
        "surface": "#F3F0FA",
        "surface_alt": "#ECE7F8",
        "border": "#DDD6F0",
        "border_soft": "#E9E3F5",
        "dot": "#CFC6E6",
        "dot_op": "0.65",
        "text_1": "#110E1C",
        "text_2": "#4D4663",
        "text_3": "#7B7391",
        "violet": "#7C3AED",
        "violet_soft": "#6D28D9",
        "violet_bg": "rgba(124,58,237,0.08)",
        "violet_border": "rgba(124,58,237,0.22)",
        "cyan": "#0284C7",
        "cyan_bg": "rgba(2,132,199,0.08)",
        "emerald": "#059669",
        "emerald_bg": "rgba(5,150,105,0.09)",
        "emerald_border": "rgba(5,150,105,0.26)",
        "amber": "#D97706",
        "glint_a": "#7C3AED",
        "glint_b": "#0284C7",
        "glint_c": "#059669",
        "ambient_1_op": "0.08",
        "ambient_2_op": "0.06",
        "ring_stroke": "#D5CDE8",
        "ring_accent": "#7C3AED",
        "tile_bg": "#FFFFFF",
        "tile_border": "#DFD8F0",
        "grid_line": "#E7E2F3",
        "mono_icon": "#262038",
        "shadow_op": "0.06",
    }


SANS = "ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Liberation Sans', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"


def build_hero(mode: str) -> str:
    t = theme_tokens(mode)
    # Generate precision tick marks around the gimbal reticle centered at (730, 126)
    cx, cy = 730, 126
    ticks = []
    for deg in range(0, 360, 10):
        rad = math.radians(deg)
        r_out = 78
        r_in = 70 if deg % 30 == 0 else 74
        x1 = cx + r_in * math.cos(rad)
        y1 = cy + r_in * math.sin(rad)
        x2 = cx + r_out * math.cos(rad)
        y2 = cy + r_out * math.sin(rad)
        sw = "1.4" if deg % 30 == 0 else "0.8"
        op = "0.78" if deg % 30 == 0 else "0.35"
        col = t["violet_soft"] if deg % 90 == 0 else t["text_3"]
        ticks.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{col}" stroke-width="{sw}" opacity="{op}" stroke-linecap="round"/>'
        )
    ticks_svg = "\n        ".join(ticks)

    name_end = "#C084FC" if mode == "dark" else "#6D28D9"
    # Small lattice nodes connecting subtly on right canvas
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 300" width="900" height="300" role="img" aria-label="M. Dinesh Kumar — AI and Data Science Developer">
  <title>M. Dinesh Kumar — AI &amp; Data Science</title>
  <defs>
    <linearGradient id="bg-{mode}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['bg_top']}"/>
      <stop offset="100%" stop-color="{t['bg_bot']}"/>
    </linearGradient>
    <radialGradient id="amb1-{mode}" cx="82%" cy="42%" r="44%">
      <stop offset="0%" stop-color="{t['violet']}" stop-opacity="{t['ambient_1_op']}"/>
      <stop offset="60%" stop-color="{t['cyan']}" stop-opacity="{float(t['ambient_2_op'])*0.55:.3f}"/>
      <stop offset="100%" stop-color="{t['bg_bot']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="amb2-{mode}" cx="16%" cy="18%" r="42%">
      <stop offset="0%" stop-color="{t['cyan']}" stop-opacity="{t['ambient_2_op']}"/>
      <stop offset="100%" stop-color="{t['bg_top']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="coreGlow-{mode}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['violet_soft']}" stop-opacity="0.42"/>
      <stop offset="55%" stop-color="{t['cyan']}" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="{t['cyan']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="nameGrad-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['text_1']}"/>
      <stop offset="62%" stop-color="{t['text_1']}"/>
      <stop offset="100%" stop-color="{name_end}"/>
    </linearGradient>
    <linearGradient id="glint-{mode}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['glint_a']}" stop-opacity="0"/>
      <stop offset="40%" stop-color="{t['glint_a']}" stop-opacity="0.95"/>
      <stop offset="55%" stop-color="{t['glint_b']}" stop-opacity="0.95"/>
      <stop offset="70%" stop-color="{t['glint_c']}" stop-opacity="0.5"/>
      <stop offset="100%" stop-color="{t['glint_c']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="sweep-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['cyan']}" stop-opacity="0"/>
      <stop offset="100%" stop-color="{t['cyan']}" stop-opacity="0.28"/>
    </linearGradient>
    <linearGradient id="arcGrad-{mode}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['violet_soft']}"/>
      <stop offset="50%" stop-color="{t['cyan']}"/>
      <stop offset="100%" stop-color="{t['emerald']}"/>
    </linearGradient>
    <pattern id="dots-{mode}" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.95" fill="{t['dot']}" opacity="{t['dot_op']}"/>
    </pattern>
    <mask id="dotFade-{mode}">
      <radialGradient id="dotFadeGrad-{mode}" cx="70%" cy="46%" r="58%">
        <stop offset="0%" stop-color="#ffffff" stop-opacity="1"/>
        <stop offset="70%" stop-color="#ffffff" stop-opacity="0.55"/>
        <stop offset="100%" stop-color="#ffffff" stop-opacity="0.1"/>
      </radialGradient>
      <rect x="0" y="0" width="900" height="300" fill="url(#dotFadeGrad-{mode})"/>
    </mask>
    <clipPath id="cardClip-{mode}">
      <rect x="1" y="1" width="898" height="298" rx="18"/>
    </clipPath>
    <style>
      .sans {{ font-family: {SANS}; }}
      .mono {{ font-family: {MONO}; }}
      .glint-rect {{
        stroke-dasharray: 220 2180;
        stroke-dashoffset: 2400;
        animation: borderRun 9s linear infinite;
      }}
      @keyframes borderRun {{
        to {{ stroke-dashoffset: 0; }}
      }}
      .spin-cw {{
        transform-origin: {cx}px {cy}px;
        animation: spinCW 28s linear infinite;
      }}
      .spin-ccw {{
        transform-origin: {cx}px {cy}px;
        animation: spinCCW 19s linear infinite;
      }}
      .spin-fast {{
        transform-origin: {cx}px {cy}px;
        animation: spinCW 9s linear infinite;
      }}
      .spin-sweep {{
        transform-origin: {cx}px {cy}px;
        animation: spinCW 7.5s linear infinite;
      }}
      @keyframes spinCW {{
        from {{ transform: rotate(0deg); }}
        to {{ transform: rotate(360deg); }}
      }}
      @keyframes spinCCW {{
        from {{ transform: rotate(360deg); }}
        to {{ transform: rotate(0deg); }}
      }}
      .pulse-dot {{
        transform-origin: 64px 55px;
        animation: livePulse 2.4s ease-in-out infinite;
      }}
      @keyframes livePulse {{
        0%, 100% {{ opacity: 1; transform: scale(1); }}
        50% {{ opacity: 0.4; transform: scale(1.55); }}
      }}
      .node-pulse-a {{
        animation: softBlink 3.6s ease-in-out infinite;
      }}
      .node-pulse-b {{
        animation: softBlink 4.2s ease-in-out 1.4s infinite;
      }}
      @keyframes softBlink {{
        0%, 100% {{ opacity: 0.95; }}
        50% {{ opacity: 0.25; }}
      }}
      .core-breathe {{
        transform-origin: {cx}px {cy}px;
        animation: breathe 4.2s ease-in-out infinite;
      }}
      @keyframes breathe {{
        0%, 100% {{ transform: scale(0.92); opacity: 0.85; }}
        50% {{ transform: scale(1.08); opacity: 1; }}
      }}
      .arm-swing {{
        transform-origin: {cx}px {cy}px;
        animation: armOsc 8s ease-in-out infinite;
      }}
      @keyframes armOsc {{
        0%, 100% {{ transform: rotate(-22deg); }}
        50% {{ transform: rotate(22deg); }}
      }}
      .arm-elbow {{
        transform-origin: {cx + 32}px {cy}px;
        animation: elbowOsc 5.5s ease-in-out infinite;
      }}
      @keyframes elbowOsc {{
        0%, 100% {{ transform: rotate(32deg); }}
        50% {{ transform: rotate(-38deg); }}
      }}
    </style>
  </defs>

  <g clip-path="url(#cardClip-{mode})">
    <!-- Base Obsidian Surface -->
    <rect x="0" y="0" width="900" height="300" fill="url(#bg-{mode})"/>
    <rect x="0" y="0" width="900" height="300" fill="url(#amb1-{mode})"/>
    <rect x="0" y="0" width="900" height="300" fill="url(#amb2-{mode})"/>
    <rect x="0" y="0" width="900" height="300" fill="url(#dots-{mode})" mask="url(#dotFade-{mode})"/>

    <!-- Subtle architectural crosshairs -->
    <line x1="566" y1="0" x2="566" y2="242" stroke="{t['grid_line']}" stroke-width="1" stroke-dasharray="3 6" opacity="0.8"/>
    <line x1="0" y1="242" x2="900" y2="242" stroke="{t['grid_line']}" stroke-width="1" opacity="0.7"/>

    <!-- Right side: Bespoke Orbital Telemetry & Kinematic Gimbal -->
    <g>
      <!-- Ambient Core Glow -->
      <circle cx="{cx}" cy="{cy}" r="94" fill="url(#coreGlow-{mode})" class="core-breathe"/>

      <!-- Outer Precision Axis Cross -->
      <line x1="{cx - 94}" y1="{cy}" x2="{cx + 94}" y2="{cy}" stroke="{t['ring_stroke']}" stroke-width="1" stroke-dasharray="2 5" opacity="0.75"/>
      <line x1="{cx}" y1="{cy - 88}" x2="{cx}" y2="{cy + 88}" stroke="{t['ring_stroke']}" stroke-width="1" stroke-dasharray="2 5" opacity="0.75"/>

      <!-- Static Outer Hairline Ring -->
      <circle cx="{cx}" cy="{cy}" r="84" fill="none" stroke="{t['ring_stroke']}" stroke-width="1" opacity="0.9"/>

      <!-- Rotating Precision Tick Ring -->
      <g class="spin-cw">
        {ticks_svg}
      </g>

      <!-- Counter-Rotating Dashed Orbit -->
      <g class="spin-ccw">
        <circle cx="{cx}" cy="{cy}" r="62" fill="none" stroke="{t['violet']}" stroke-width="1.2" stroke-dasharray="12 7 3 7" opacity="0.62"/>
        <circle cx="{cx + 62}" cy="{cy}" r="3.2" fill="{t['violet_soft']}"/>
        <circle cx="{cx - 62}" cy="{cy}" r="2.2" fill="{t['cyan']}" opacity="0.85"/>
      </g>

      <!-- Radar / Orbital Sweep Sector -->
      <g class="spin-sweep">
        <path d="M {cx} {cy} L {cx + 55} {cy} A 55 55 0 0 0 {cx + 38.9} {cy - 38.9} Z" fill="url(#sweep-{mode})"/>
        <line x1="{cx}" y1="{cy}" x2="{cx + 55}" y2="{cy}" stroke="{t['cyan']}" stroke-width="1" opacity="0.65"/>
      </g>

      <!-- Elliptical Inclined Satellite Track -->
      <ellipse cx="{cx}" cy="{cy}" rx="78" ry="29" fill="none" stroke="{t['cyan']}" stroke-width="1" opacity="0.3" transform="rotate(-22 {cx} {cy})"/>
      <g transform="rotate(-22 {cx} {cy})">
        <circle r="3" fill="{t['emerald']}">
          <animateMotion dur="6.4s" repeatCount="indefinite"
            path="M {cx - 78},{cy} a 78,29 0 1,0 156,0 a 78,29 0 1,0 -156,0"/>
        </circle>
      </g>

      <!-- Inner Gradient Ring + Sweep Envelope Ghost Arc -->
      <circle cx="{cx}" cy="{cy}" r="44" fill="none" stroke="{t['ring_stroke']}" stroke-width="1"/>
      <path d="M {cx + 49} {cy - 22} A 54 54 0 0 1 {cx + 49} {cy + 22}" fill="none" stroke="{t['emerald']}" stroke-width="0.9" stroke-dasharray="2 3" opacity="0.38"/>
      <g class="spin-fast">
        <path d="M {cx} {cy - 44} A 44 44 0 0 1 {cx + 44} {cy}" fill="none" stroke="url(#arcGrad-{mode})" stroke-width="2" stroke-linecap="round"/>
      </g>

      <!-- Articulated 2-Link Kinematic Vector inside Core -->
      <g class="arm-swing">
        <line x1="{cx}" y1="{cy}" x2="{cx + 32}" y2="{cy}" stroke="{t['text_1']}" stroke-width="2" stroke-linecap="round" opacity="0.9"/>
        <g class="arm-elbow">
          <line x1="{cx + 32}" y1="{cy}" x2="{cx + 55}" y2="{cy}" stroke="{t['cyan']}" stroke-width="1.8" stroke-linecap="round" opacity="0.95"/>
          <circle cx="{cx + 55}" cy="{cy}" r="3" fill="{t['emerald']}"/>
          <circle cx="{cx + 55}" cy="{cy}" r="6.5" fill="none" stroke="{t['emerald']}" stroke-width="0.9" opacity="0.45"/>
        </g>
        <circle cx="{cx + 32}" cy="{cy}" r="3.2" fill="{t['bg_top']}" stroke="{t['violet_soft']}" stroke-width="1.8"/>
      </g>

      <!-- Center Origin Pivot -->
      <circle cx="{cx}" cy="{cy}" r="5.5" fill="{t['bg_top']}" stroke="{t['text_1']}" stroke-width="1.8"/>
      <circle cx="{cx}" cy="{cy}" r="2" fill="{t['violet_soft']}"/>

      <!-- Telemetry Corner Readouts (clear of reticle!) -->
      <text x="588" y="32" class="mono" font-size="9.2" letter-spacing="1.1" fill="{t['text_3']}">SYS // NOMINAL</text>
      <text x="870" y="32" class="mono" font-size="9.2" letter-spacing="0.7" fill="{t['text_3']}" text-anchor="end">10.90°N  76.90°E</text>
      <circle cx="592" cy="224" r="2.2" fill="{t['cyan']}" class="node-pulse-b"/>
      <text x="601" y="227" class="mono" font-size="8.9" letter-spacing="0.85" fill="{t['text_3']}">IST · UTC+05:30</text>
      <text x="859" y="227" class="mono" font-size="8.9" letter-spacing="0.85" fill="{t['text_3']}" text-anchor="end">VECTOR ACTIVE</text>
      <circle cx="868" cy="224" r="2.2" fill="{t['violet_soft']}" class="node-pulse-a"/>
    </g>

    <!-- Left Column: Editorial Identity (100% opaque immediately — never invisible on frame 0!) -->
    <g>
      <!-- Status Pill -->
      <g>
        <rect x="46" y="40" width="234" height="30" rx="15" fill="{t['emerald_bg']}" stroke="{t['emerald_border']}" stroke-width="1"/>
        <circle cx="64" cy="55" r="3.6" fill="{t['emerald']}" class="pulse-dot"/>
        <circle cx="64" cy="55" r="3.6" fill="{t['emerald']}"/>
        <text x="78" y="59" class="mono" font-size="10.1" font-weight="600" letter-spacing="1.0" fill="{t['emerald']}">BUILDING · ETTIMADAI, IN</text>
      </g>

      <!-- Name & Positioning -->
      <g>
        <text x="46" y="128" class="sans" font-size="44" font-weight="700" letter-spacing="-1.2" fill="url(#nameGrad-{mode})">M. Dinesh Kumar</text>
        <text x="48" y="162" class="sans" font-size="15.5" font-weight="400" fill="{t['text_2']}">Turning data into <tspan fill="{t['text_1']}" font-weight="600">intelligence</tspan>. Building <tspan fill="{t['text_1']}" font-weight="600">systems that matter</tspan>.</text>
        <text x="48" y="194" class="mono" font-size="11.2" letter-spacing="0.25" fill="{t['text_3']}">B.Tech · Artificial Intelligence &amp; Data Science · 2025–2029</text>
        <text x="48" y="214" class="mono" font-size="10.8" letter-spacing="0.2" fill="{t['text_3']}">Amrita Vishwa Vidyapeetham, Coimbatore</text>
      </g>

      <!-- Bottom Meta Rail -->
      <g>
        <text x="48" y="274" class="mono" font-size="10.6" letter-spacing="1.05" fill="{t['text_2']}">
          <tspan fill="{t['violet_soft']}">●</tspan>  APPLIED AI &amp; ML
          <tspan dx="18" fill="{t['cyan']}">●</tspan>  FULL-STACK SYSTEMS
          <tspan dx="18" fill="{t['emerald']}">●</tspan>  ALGORITHMS &amp; DSA
        </text>
        <text x="868" y="274" class="mono" font-size="10.2" letter-spacing="0.8" fill="{t['text_3']}" text-anchor="end">@maddeladineshkumar</text>
      </g>
    </g>
  </g>

  <!-- Crisp Hairline Border + Animated Travelling Specular Glint -->
  <rect x="1" y="1" width="898" height="298" rx="18" fill="none" stroke="{t['border']}" stroke-width="1.2"/>
  <rect x="1" y="1" width="898" height="298" rx="18" fill="none" stroke="url(#glint-{mode})" stroke-width="1.6" class="glint-rect"/>
</svg>
"""


def build_focus_strip(mode: str) -> str:
    t = theme_tokens(mode)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 148" width="900" height="148" role="img" aria-label="Core engineering focus areas">
  <title>Engineering Focus</title>
  <defs>
    <linearGradient id="fbg-{mode}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['bg_top']}"/>
      <stop offset="100%" stop-color="{t['bg_bot']}"/>
    </linearGradient>
    <style>
      .sans {{ font-family: {SANS}; }}
      .mono {{ font-family: {MONO}; }}
      .p1 {{ animation: blinkNode 2.6s ease-in-out infinite; }}
      .p2 {{ animation: blinkNode 2.6s ease-in-out 0.85s infinite; }}
      .p3 {{ animation: blinkNode 2.6s ease-in-out 1.7s infinite; }}
      @keyframes blinkNode {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.3; }}
      }}
      .bar1 {{ animation: barPulse 3.2s ease-in-out infinite; transform-origin: left center; }}
      .bar2 {{ animation: barPulse 3.2s ease-in-out 0.6s infinite; transform-origin: left center; }}
      .bar3 {{ animation: barPulse 3.2s ease-in-out 1.2s infinite; transform-origin: left center; }}
      @keyframes barPulse {{
        0%, 100% {{ opacity: 0.95; }}
        50% {{ opacity: 0.38; }}
      }}
      .edgeFlow {{
        stroke-dasharray: 6 12;
        animation: dashMove 3.2s linear infinite;
      }}
      @keyframes dashMove {{
        to {{ stroke-dashoffset: -36; }}
      }}
    </style>
  </defs>

  <!-- Card 1: AI & Applied ML -->
  <g>
    <rect x="0.75" y="0.75" width="288.5" height="146.5" rx="14" fill="url(#fbg-{mode})" stroke="{t['border']}" stroke-width="1.2"/>
    <text x="22" y="34" class="mono" font-size="10.2" letter-spacing="1.1" fill="{t['violet_soft']}">01 // FOCUS</text>
    <!-- Mini Animated Neural Graph -->
    <g transform="translate(216, 18)">
      <line x1="6" y1="6" x2="26" y2="14" stroke="{t['violet']}" stroke-width="1" opacity="0.5" class="edgeFlow"/>
      <line x1="6" y1="22" x2="26" y2="14" stroke="{t['violet']}" stroke-width="1" opacity="0.5" class="edgeFlow"/>
      <line x1="26" y1="14" x2="46" y2="8" stroke="{t['violet_soft']}" stroke-width="1" opacity="0.55" class="edgeFlow"/>
      <line x1="26" y1="14" x2="46" y2="20" stroke="{t['violet_soft']}" stroke-width="1" opacity="0.55" class="edgeFlow"/>
      <circle cx="6" cy="6" r="2.7" fill="{t['violet_soft']}" class="p1"/>
      <circle cx="6" cy="22" r="2.7" fill="{t['violet']}" class="p2"/>
      <circle cx="26" cy="14" r="3.2" fill="{t['text_1']}" class="p2"/>
      <circle cx="46" cy="8" r="2.7" fill="{t['violet_soft']}" class="p3"/>
      <circle cx="46" cy="20" r="2.7" fill="{t['cyan']}" class="p1"/>
    </g>
    <text x="22" y="70" class="sans" font-size="16" font-weight="650" fill="{t['text_1']}">AI &amp; Applied ML</text>
    <text x="22" y="96" class="sans" font-size="12.5" fill="{t['text_2']}">Modeling, computer vision, rigorous</text>
    <text x="22" y="114" class="sans" font-size="12.5" fill="{t['text_2']}">evaluation &amp; uncertainty-aware inference.</text>
    <line x1="22" y1="131" x2="66" y2="131" stroke="{t['violet_soft']}" stroke-width="2" stroke-linecap="round" opacity="0.7"/>
  </g>

  <!-- Card 2: Full-Stack Systems -->
  <g transform="translate(305, 0)">
    <rect x="0.75" y="0.75" width="288.5" height="146.5" rx="14" fill="url(#fbg-{mode})" stroke="{t['border']}" stroke-width="1.2"/>
    <text x="22" y="34" class="mono" font-size="10.2" letter-spacing="1.1" fill="{t['cyan']}">02 // FOCUS</text>
    <!-- Mini Animated Stack Layers -->
    <g transform="translate(220, 18)">
      <rect x="0" y="2" width="44" height="5" rx="2.5" fill="{t['cyan']}" class="bar1"/>
      <rect x="6" y="12" width="38" height="5" rx="2.5" fill="{t['cyan']}" opacity="0.7" class="bar2"/>
      <rect x="12" y="22" width="32" height="5" rx="2.5" fill="{t['violet_soft']}" opacity="0.75" class="bar3"/>
    </g>
    <text x="22" y="70" class="sans" font-size="16" font-weight="650" fill="{t['text_1']}">Full-Stack Systems</text>
    <text x="22" y="96" class="sans" font-size="12.5" fill="{t['text_2']}">TypeScript, React, Python APIs, Docker</text>
    <text x="22" y="114" class="sans" font-size="12.5" fill="{t['text_2']}">&amp; tactile, high-craft web interfaces.</text>
    <line x1="22" y1="131" x2="66" y2="131" stroke="{t['cyan']}" stroke-width="2" stroke-linecap="round" opacity="0.75"/>
  </g>

  <!-- Card 3: Algorithmic Engineering -->
  <g transform="translate(610, 0)">
    <rect x="0.75" y="0.75" width="289.25" height="146.5" rx="14" fill="url(#fbg-{mode})" stroke="{t['border']}" stroke-width="1.2"/>
    <text x="22" y="34" class="mono" font-size="10.2" letter-spacing="1.1" fill="{t['emerald']}">03 // FOCUS</text>
    <!-- Mini Animated Binary Tree -->
    <g transform="translate(220, 18)">
      <line x1="24" y1="5" x2="11" y2="16" stroke="{t['emerald']}" stroke-width="1" opacity="0.55"/>
      <line x1="24" y1="5" x2="37" y2="16" stroke="{t['emerald']}" stroke-width="1" opacity="0.55"/>
      <line x1="11" y1="16" x2="4" y2="26" stroke="{t['text_3']}" stroke-width="0.9" opacity="0.55"/>
      <line x1="11" y1="16" x2="18" y2="26" stroke="{t['emerald']}" stroke-width="1" opacity="0.7"/>
      <line x1="37" y1="16" x2="30" y2="26" stroke="{t['text_3']}" stroke-width="0.9" opacity="0.55"/>
      <line x1="37" y1="16" x2="44" y2="26" stroke="{t['text_3']}" stroke-width="0.9" opacity="0.55"/>
      <circle cx="24" cy="5" r="2.8" fill="{t['emerald']}" class="p1"/>
      <circle cx="11" cy="16" r="2.6" fill="{t['emerald']}" class="p2"/>
      <circle cx="37" cy="16" r="2.6" fill="{t['text_3']}"/>
      <circle cx="4" cy="26" r="2.1" fill="{t['text_3']}"/>
      <circle cx="18" cy="26" r="2.7" fill="{t['text_1']}" class="p3"/>
      <circle cx="30" cy="26" r="2.1" fill="{t['text_3']}"/>
      <circle cx="44" cy="26" r="2.1" fill="{t['text_3']}"/>
    </g>
    <text x="22" y="70" class="sans" font-size="16" font-weight="650" fill="{t['text_1']}">Algorithmic Engineering</text>
    <text x="22" y="96" class="sans" font-size="12.5" fill="{t['text_2']}">Java OOP, data structures, systems</text>
    <text x="22" y="114" class="sans" font-size="12.5" fill="{t['text_2']}">thinking &amp; clean software architecture.</text>
    <line x1="22" y1="131" x2="66" y2="131" stroke="{t['emerald']}" stroke-width="2" stroke-linecap="round" opacity="0.75"/>
  </g>
</svg>
"""


def build_stack(mode: str) -> str:
    t = theme_tokens(mode)

    # Clean, uniform monochrome-with-subtle-accent tiles (no loud rainbow pills!)
    row1 = [
        ("Python", "#3B82F6", "PY"),
        ("TypeScript", "#38BDF8", "TS"),
        ("Java", "#F97316", "JV"),
        ("C", "#94A3B8", "C"),
        ("JavaScript", "#EAB308", "JS"),
        ("SQL", "#0EA5E9", "SQ"),
        ("HTML / CSS", "#EC4899", "UI"),
    ]
    row2 = [
        ("React", "#22D3EE", "RC"),
        ("Next.js", t["text_1"], "NX"),
        ("FastAPI", "#10B981", "FA"),
        ("Docker", "#38BDF8", "DK"),
        ("PostgreSQL", "#60A5FA", "PG"),
        ("Git", "#F97316", "GT"),
        ("Linux", "#A855F7", "LX"),
    ]

    tiles = []
    start_x = 24
    tile_w = 116
    tile_h = 44
    gap = 7

    for r_idx, items in enumerate((row1, row2)):
        y = 54 + r_idx * 56
        for i, (label, dot_col, code) in enumerate(items):
            x = start_x + i * (tile_w + gap)
            delay = f"{(i * 0.16 + r_idx * 0.45):.2f}s"
            tiles.append(
                f"""    <g>
      <rect x="{x}" y="{y}" width="{tile_w}" height="{tile_h}" rx="10" fill="{t['tile_bg']}" stroke="{t['tile_border']}" stroke-width="1"/>
      <rect x="{x + 9}" y="{y + 11}" width="22" height="22" rx="6" fill="{dot_col}" fill-opacity="0.14" stroke="{dot_col}" stroke-opacity="0.35" stroke-width="0.9"/>
      <text x="{x + 20}" y="{y + 25.5}" class="mono" font-size="8.6" font-weight="700" text-anchor="middle" fill="{dot_col}">{code}</text>
      <text x="{x + 39}" y="{y + 26}" class="sans" font-size="11.6" font-weight="550" fill="{t['text_1']}">{label}</text>
      <circle cx="{x + tile_w - 9}" cy="{y + 10}" r="1.4" fill="{dot_col}" opacity="0.0">
        <animate attributeName="opacity" values="0;0.75;0" dur="4.8s" begin="{delay}" repeatCount="indefinite"/>
      </circle>
    </g>"""
            )

    tiles_svg = "\n".join(tiles)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 176" width="900" height="176" role="img" aria-label="Technical stack and tools">
  <title>Stack &amp; Tooling</title>
  <defs>
    <linearGradient id="sbg-{mode}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['bg_top']}"/>
      <stop offset="100%" stop-color="{t['bg_bot']}"/>
    </linearGradient>
    <style>
      .sans {{ font-family: {SANS}; }}
      .mono {{ font-family: {MONO}; }}
    </style>
  </defs>

  <rect x="0.75" y="0.75" width="898.5" height="174.5" rx="16" fill="url(#sbg-{mode})" stroke="{t['border']}" stroke-width="1.2"/>
  <text x="26" y="34" class="mono" font-size="10.5" letter-spacing="1.2" fill="{t['text_3']}">STACK &amp; TOOLING</text>
  <text x="874" y="34" class="mono" font-size="10" letter-spacing="0.8" fill="{t['text_3']}" text-anchor="end">LANGUAGES · FRAMEWORKS · INFRA</text>
  <line x1="24" y1="44" x2="876" y2="44" stroke="{t['border_soft']}" stroke-width="1"/>
{tiles_svg}
</svg>
"""


def build_portfolio_card(mode: str) -> str:
    t = theme_tokens(mode)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 108" width="900" height="108" role="img" aria-label="Portfolio — itsdinesh.online">
  <title>Portfolio — itsdinesh.online</title>
  <defs>
    <linearGradient id="pbg-{mode}" x1="0" y1="0" x2="1" y2="0.4">
      <stop offset="0%" stop-color="{t['bg_top']}"/>
      <stop offset="70%" stop-color="{t['surface']}"/>
      <stop offset="100%" stop-color="{t['bg_top']}"/>
    </linearGradient>
    <linearGradient id="pglint-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['glint_a']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t['glint_b']}" stop-opacity="0.85"/>
      <stop offset="100%" stop-color="{t['glint_c']}" stop-opacity="0"/>
    </linearGradient>
    <pattern id="pdots-{mode}" width="20" height="20" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.85" fill="{t['dot']}" opacity="{t['dot_op']}"/>
    </pattern>
    <clipPath id="pclip-{mode}">
      <rect x="0.75" y="0.75" width="898.5" height="106.5" rx="16"/>
    </clipPath>
    <style>
      .sans {{ font-family: {SANS}; }}
      .mono {{ font-family: {MONO}; }}
      .arrow-glide {{
        animation: glideX 2.6s ease-in-out infinite;
      }}
      @keyframes glideX {{
        0%, 100% {{ transform: translate(0, 0); }}
        50% {{ transform: translate(4px, -3px); }}
      }}
      .live-p {{
        animation: pBlink 2.2s ease-in-out infinite;
      }}
      @keyframes pBlink {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.35; }}
      }}
      .p-glint {{
        stroke-dasharray: 160 1850;
        stroke-dashoffset: 2010;
        animation: pRun 8.5s linear infinite;
      }}
      @keyframes pRun {{
        to {{ stroke-dashoffset: 0; }}
      }}
    </style>
  </defs>

  <g clip-path="url(#pclip-{mode})">
    <rect x="0" y="0" width="900" height="108" fill="url(#pbg-{mode})"/>
    <rect x="520" y="0" width="380" height="108" fill="url(#pdots-{mode})" opacity="0.75"/>

    <!-- Live Pill -->
    <rect x="28" y="25" width="96" height="22" rx="11" fill="{t['emerald_bg']}" stroke="{t['emerald_border']}" stroke-width="0.9"/>
    <circle cx="42" cy="36" r="3" fill="{t['emerald']}" class="live-p"/>
    <text x="52" y="39.5" class="mono" font-size="9.5" font-weight="600" letter-spacing="0.9" fill="{t['emerald']}">LIVE · WEB</text>

    <!-- Title & Subtitle -->
    <text x="28" y="74" class="sans" font-size="19" font-weight="650" fill="{t['text_1']}">Personal Portfolio</text>
    <text x="208" y="74" class="mono" font-size="12.5" fill="{t['text_3']}">·</text>
    <text x="224" y="74" class="mono" font-size="12.8" fill="{t['violet_soft']}">itsdinesh.online</text>
    <text x="28" y="93" class="sans" font-size="12" fill="{t['text_2']}">Interactive overview of background, technical craft, and contact channels.</text>

    <!-- Right Action Chip -->
    <rect x="758" y="34" width="114" height="40" rx="20" fill="{t['surface_alt']}" stroke="{t['border']}" stroke-width="1"/>
    <text x="802" y="58.5" class="mono" font-size="11.2" font-weight="600" letter-spacing="0.6" text-anchor="middle" fill="{t['text_1']}">VISIT</text>
    <g class="arrow-glide">
      <line x1="834" y1="59" x2="846" y2="47" stroke="{t['cyan']}" stroke-width="1.8" stroke-linecap="round"/>
      <polyline points="838 47 846 47 846 55" fill="none" stroke="{t['cyan']}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
    </g>
  </g>

  <rect x="0.75" y="0.75" width="898.5" height="106.5" rx="16" fill="none" stroke="{t['border']}" stroke-width="1.2"/>
  <rect x="0.75" y="0.75" width="898.5" height="106.5" rx="16" fill="none" stroke="url(#pglint-{mode})" stroke-width="1.4" class="p-glint"/>
</svg>
"""


def build_footer(mode: str) -> str:
    t = theme_tokens(mode)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 72" width="900" height="72" role="img" aria-label="Footer divider">
  <title>Footer</title>
  <defs>
    <linearGradient id="wgrad-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['violet']}" stop-opacity="0"/>
      <stop offset="30%" stop-color="{t['violet_soft']}" stop-opacity="0.75"/>
      <stop offset="65%" stop-color="{t['cyan']}" stop-opacity="0.8"/>
      <stop offset="100%" stop-color="{t['emerald']}" stop-opacity="0"/>
    </linearGradient>
    <style>
      .mono {{ font-family: {MONO}; }}
      .wave-flow {{
        stroke-dasharray: 180 720;
        stroke-dashoffset: 900;
        animation: flowX 6.5s linear infinite;
      }}
      @keyframes flowX {{
        to {{ stroke-dashoffset: 0; }}
      }}
    </style>
  </defs>

  <!-- Subtle Hairline Base -->
  <line x1="20" y1="22" x2="880" y2="22" stroke="{t['border_soft']}" stroke-width="1"/>
  <!-- Animated Signal Pulse along Hairline -->
  <path d="M 20 22 L 320 22 Q 338 22 346 11 T 370 22 Q 378 33 390 22 L 880 22"
        fill="none" stroke="url(#wgrad-{mode})" stroke-width="1.6" stroke-linecap="round" class="wave-flow"/>
  <text x="450" y="50" class="mono" font-size="10.2" letter-spacing="1.0" text-anchor="middle" fill="{t['text_3']}">MADDELA DINESH KUMAR  ·  AI &amp; DATA SCIENCE  ·  COIMBATORE, IN</text>
</svg>
"""


def main():
    builders = {
        "hero": build_hero,
        "focus-strip": build_focus_strip,
        "stack": build_stack,
        "portfolio-card": build_portfolio_card,
        "footer": build_footer,
    }
    for name, fn in builders.items():
        for mode in ("dark", "light"):
            out = ASSETS_DIR / f"{name}-{mode}.svg"
            out.write_text(fn(mode), encoding="utf-8")
            print(f"Wrote {out.name} ({len(out.read_text(encoding='utf-8'))} bytes)")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Generate Carbon & Signal Copper v3 animated GitHub profile SVGs (dark + light pairs).

Produces:
  - assets/hero-dark.svg, assets/hero-light.svg      (perspective topographic ridge terrain)
  - assets/activity-dark.svg, assets/activity-light.svg (live weekly momentum spline)
  - assets/portfolio-dark.svg, assets/portfolio-light.svg (minimal mdinesh.online strip)

When GH_STATS_TOKEN is provided (e.g. in GitHub Actions), refreshes real public +
private contribution data and language byte ratios live from GitHub API.
"""

from __future__ import annotations

import datetime as dt
import json
import math
import os
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
ASSETS_DIR = ROOT / "assets"
USERNAME = "maddeladineshkumar"

SANS = "ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Liberation Sans', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"


def fetch_graphql(token: str) -> dict:
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                color
              }
            }
          }
        }
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"login": USERNAME}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "maddeladineshkumar-profile-v3",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_languages(token: str) -> dict[str, int]:
    req = urllib.request.Request(
        "https://api.github.com/user/repos?per_page=100&affiliation=owner",
        headers={
            "Authorization": f"bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "maddeladineshkumar-profile-v3",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        repos = json.loads(resp.read().decode("utf-8"))
    totals: dict[str, int] = {}
    for repo in repos:
        if repo.get("fork") or repo.get("name", "").lower() == USERNAME.lower():
            continue
        lang_url = repo.get("languages_url")
        if not lang_url:
            continue
        lreq = urllib.request.Request(
            lang_url,
            headers={
                "Authorization": f"bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "maddeladineshkumar-profile-v3",
            },
        )
        with urllib.request.urlopen(lreq, timeout=15) as lresp:
            langs = json.loads(lresp.read().decode("utf-8"))
        for k, v in langs.items():
            totals[k] = totals.get(k, 0) + int(v)
    return dict(sorted(totals.items(), key=lambda kv: -kv[1]))


def load_data() -> tuple[dict, dict[str, int], str]:
    cal_path = DATA_DIR / "contrib_calendar.json"
    lang_path = DATA_DIR / "languages.json"

    cached_cal = json.loads(cal_path.read_text(encoding="utf-8"))
    cached_langs = json.loads(lang_path.read_text(encoding="utf-8"))
    updated_label = ""

    pat = os.environ.get("GH_STATS_TOKEN", "").strip()
    if pat:
        live_cal = fetch_graphql(pat)
        live_total = live_cal["data"]["user"]["contributionsCollection"]["contributionCalendar"]["totalContributions"]
        if live_total >= 0:
            cal_path.write_text(json.dumps(live_cal, indent=2) + "\n", encoding="utf-8")
            cached_cal = live_cal
            updated_label = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        try:
            live_langs = fetch_languages(pat)
            if live_langs:
                lang_path.write_text(json.dumps(live_langs, indent=2) + "\n", encoding="utf-8")
                cached_langs = live_langs
        except Exception as exc:
            print(f"Warning: language refresh skipped ({exc})")

    if not updated_label:
        days = [
            d
            for w in cached_cal["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
            for d in w["contributionDays"]
        ]
        updated_label = f"synced {days[-1]['date']}" if days else "snapshot"

    return cached_cal, cached_langs, updated_label


def tokens(mode: str) -> dict:
    """Warm Matte Carbon & Signal Copper (dark) / Archival Cotton & Terracotta (light).

    Zero violet, zero purple, zero neon cliché — inspired by Braun / Leica editorial design.
    """
    if mode == "dark":
        return {
            "bg0": "#0C0C0B",
            "bg1": "#131210",
            "bg2": "#090908",
            "surface": "#191815",
            "border": "#2A2824",
            "border_soft": "#1F1E1A",
            "text_1": "#F4F0E8",
            "text_2": "#A8A298",
            "text_3": "#706B63",
            "accent": "#E57A44",       # Signal Copper
            "accent_hi": "#F2A65A",    # Burnished Amber
            "accent_lo": "#C44D2D",    # Deep Vermilion
            "brass": "#DFBE8A",        # Warm Brass
            "sage": "#6DA38D",         # Mineral Sage
            "glow_op_1": "0.20",
            "glow_op_2": "0.10",
            "ridge_fill_far": "#141311",
            "ridge_fill_near": "#0C0C0B",
            "ridge_stroke_far": "#36332D",
            "ridge_stroke_mid": "#686258",
            "ridge_stroke_near": "#D4CEC2",
            "dot": "#34322C",
            "dot_op": "0.42",
            "curve_fill_op": "0.26",
            "comet_core": "#F4F0E8",
            "comet_glow": "#E57A44",
        }
    return {
        "bg0": "#FAF8F4",
        "bg1": "#F2EDE4",
        "bg2": "#F7F4EE",
        "surface": "#E9E3D8",
        "border": "#D7D0C3",
        "border_soft": "#E5DFD3",
        "text_1": "#161513",
        "text_2": "#545048",
        "text_3": "#827C72",
        "accent": "#C85028",       # Terracotta Copper
        "accent_hi": "#D9772B",    # Warm Amber
        "accent_lo": "#A63A1F",    # Oxide Red
        "brass": "#A67C37",        # Aged Brass
        "sage": "#2E6E58",         # Botanical Sage
        "glow_op_1": "0.11",
        "glow_op_2": "0.06",
        "ridge_fill_far": "#EFEAE0",
        "ridge_fill_near": "#FAF8F4",
        "ridge_stroke_far": "#CEC6B8",
        "ridge_stroke_mid": "#91897C",
        "ridge_stroke_near": "#2B2925",
        "dot": "#CBC3B5",
        "dot_op": "0.52",
        "curve_fill_op": "0.17",
        "comet_core": "#161513",
        "comet_glow": "#C85028",
    }


def catmull_rom_path(points: list[tuple[float, float]]) -> str:
    """Convert polyline points into a smooth compact SVG cubic Bezier spline."""
    if len(points) < 2:
        return ""
    d = [f"M{points[0][0]:.1f} {points[0][1]:.1f}"]
    n = len(points)
    for i in range(n - 1):
        p0 = points[max(i - 1, 0)]
        p1 = points[i]
        p2 = points[i + 1]
        p3 = points[min(i + 2, n - 1)]
        cp1x = p1[0] + (p2[0] - p0[0]) / 6.0
        cp1y = p1[1] + (p2[1] - p0[1]) / 6.0
        cp2x = p2[0] - (p3[0] - p1[0]) / 6.0
        cp2y = p2[1] - (p3[1] - p1[1]) / 6.0
        d.append(f"C{cp1x:.1f} {cp1y:.1f} {cp2x:.1f} {cp2y:.1f} {p2[0]:.1f} {p2[1]:.1f}")
    return "".join(d)


def hex_lerp(h1: str, h2: str, t: float) -> str:
    """Linearly interpolate two #RRGGBB colors."""
    t = max(0.0, min(1.0, t))
    c1 = [int(h1[i : i + 2], 16) for i in (1, 3, 5)]
    c2 = [int(h2[i : i + 2], 16) for i in (1, 3, 5)]
    out = [round(a + (b - a) * t) for a, b in zip(c1, c2)]
    return f"#{out[0]:02X}{out[1]:02X}{out[2]:02X}"


def ridge_elevation(u: float, v: float, phase: float) -> float:
    """Height field (0..1+) for the right-side perspective topographic terrain.

    u in [0, 1]: horizontal coordinate across terrain slice
    v in [0, 1]: depth row (0 = far back, 1 = foreground)
    phase in [0, 2*pi): seamless periodic animation phase
    """
    # Gentle edge window so ridges settle cleanly to baseline at left/right margins
    window = math.sin(math.pi * u) ** 1.35

    # Primary sculptural mountain ridge sweeping diagonally across the canvas
    c1 = 0.56 + 0.08 * math.sin(phase + v * 2.4)
    p1 = math.exp(-((u - c1) / 0.145) ** 2) * (0.92 + 0.22 * math.sin(v * math.pi * 1.15 - 0.18))

    # Secondary lower shoulder peak (creates asymmetric natural topography)
    c2 = 0.30 + 0.06 * math.cos(phase + v * 2.1)
    p2 = math.exp(-((u - c2) / 0.12) ** 2) * (0.52 + 0.16 * math.cos(v * 2.6 - 0.5))

    # Tertiary crisp foothill on far right
    c3 = 0.79 + 0.04 * math.sin(phase + v * 1.8 + 1.0)
    p3 = math.exp(-((u - c3) / 0.095) ** 2) * (0.44 + 0.18 * math.sin(v * 3.1 + 0.4))

    # Travelling harmonic signal ripples across the ridge
    ripples = (
        0.105 * math.sin(u * 13.0 - phase + v * 3.8)
        + 0.055 * math.cos(u * 23.0 + phase - v * 2.5)
    )

    raw = (p1 + p2 + p3 + ripples + 0.05) * window
    return max(0.0, raw)


def build_terrain_svg(mode: str, t: dict) -> str:
    """Build 14 back-to-front occluded topographic ridges with smooth SMIL wave morphing."""
    n_rows = 14
    n_pts = 18
    phases = [0.0, math.pi * 0.5, math.pi, math.pi * 1.5, math.tau]

    # Perspective bounds cleanly below ELEV // FIELD 01 label
    y_back = 104.0
    y_front = 266.0
    base_pad = 28.0
    x_center = 696.0
    half_w_back = 144.0
    half_w_front = 212.0

    # Curated highlight ridges for subtle sculptural hierarchy
    highlight_copper = {8, 9}
    highlight_sage = {4}
    highlight_brass = {11}

    layers = []
    for r in range(n_rows):
        v = r / (n_rows - 1)
        v_persp = v ** 1.18
        base_y = y_back + v_persp * (y_front - y_back)
        half_w = half_w_back + v_persp * (half_w_front - half_w_back)
        x_left = x_center - half_w
        x_right = x_center + half_w
        amp = 38.0 + v_persp * 24.0

        stroke_frames = []
        fill_frames = []
        for ph in phases:
            pts = []
            for j in range(n_pts):
                u = j / (n_pts - 1)
                x = x_left + u * (x_right - x_left)
                h = ridge_elevation(u, v, ph)
                y = base_y - h * amp
                pts.append((x, y))
            s_d = catmull_rom_path(pts)
            f_d = f"{s_d}L{x_right:.1f} {base_y + base_pad:.1f}L{x_left:.1f} {base_y + base_pad:.1f}Z"
            stroke_frames.append(s_d)
            fill_frames.append(f_d)

        # Match card bg fill exactly so occlusion looks completely seamless (no floating box!)
        fill_col = t["bg0"]
        stroke_op = 0.28 + 0.64 * v
        sw = 0.95 + 0.65 * v

        if r in highlight_copper:
            stroke_col = f"url(#ridgeCopper-{mode})"
            sw = 1.9 if r == 9 else 1.35
            stroke_op = 0.98 if r == 9 else 0.72
        elif r in highlight_sage:
            stroke_col = t["sage"]
            sw = 1.25
            stroke_op = 0.70
        elif r in highlight_brass:
            stroke_col = t["brass"]
            sw = 1.35
            stroke_op = 0.78
        elif v < 0.5:
            stroke_col = hex_lerp(t["ridge_stroke_far"], t["ridge_stroke_mid"], v * 2.0)
        else:
            stroke_col = hex_lerp(t["ridge_stroke_mid"], t["ridge_stroke_near"], (v - 0.5) * 2.0)

        dur = 11.5
        s_vals = ";".join(stroke_frames)
        f_vals = ";".join(fill_frames)

        glow_path = ""
        if r == 9:
            glow_path = (
                f'<path d="{stroke_frames[0]}" fill="none" stroke="{t["accent"]}" '
                f'stroke-width="6.5" stroke-opacity="0.16" stroke-linecap="round">'
                f'<animate attributeName="d" dur="{dur}s" repeatCount="indefinite" values="{s_vals}"/>'
                f"</path>"
            )

        layers.append(
            f"<g>"
            f'<path d="{fill_frames[0]}" fill="{fill_col}" fill-opacity="0.98">'
            f'<animate attributeName="d" dur="{dur}s" repeatCount="indefinite" values="{f_vals}"/>'
            f"</path>"
            f"{glow_path}"
            f'<path d="{stroke_frames[0]}" fill="none" stroke="{stroke_col}" '
            f'stroke-width="{sw:.2f}" stroke-opacity="{stroke_op:.2f}" stroke-linecap="round">'
            f'<animate attributeName="d" dur="{dur}s" repeatCount="indefinite" values="{s_vals}"/>'
            f"</path>"
            f"</g>"
        )

    # Fine elevation reference ticks beneath the foreground ridge
    ticks = []
    tick_y = y_front + 18
    for i in range(13):
        tx = (x_center - half_w_front + 18) + i * ((2 * half_w_front - 36) / 12.0)
        th = 6.0 if i % 4 == 0 else 3.2
        col = t["accent"] if i == 8 else t["border"]
        ticks.append(
            f'<line x1="{tx:.1f}" y1="{tick_y:.1f}" x2="{tx:.1f}" y2="{tick_y + th:.1f}" '
            f'stroke="{col}" stroke-width="1"/>'
        )

    return "\n".join(layers) + "\n" + "".join(ticks)


def build_hero(mode: str) -> str:
    t = tokens(mode)
    terrain_svg = build_terrain_svg(mode, t)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 356" width="920" height="356" role="img" aria-label="M. Dinesh Kumar — AI and Data Science">
  <title>M. Dinesh Kumar — AI &amp; Data Science</title>
  <defs>
    <linearGradient id="hbg-{mode}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bg0']}"/>
      <stop offset="55%" stop-color="{t['bg1']}"/>
      <stop offset="100%" stop-color="{t['bg2']}"/>
    </linearGradient>

    <!-- Subtle Warm Ambient Backlight Behind Terrain Peaks (Zero Purple) -->
    <radialGradient id="peakGlow-{mode}" cx="74%" cy="46%" r="36%">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="{t['glow_op_1']}"/>
      <stop offset="55%" stop-color="{t['brass']}" stop-opacity="{t['glow_op_2']}"/>
      <stop offset="100%" stop-color="{t['bg0']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="sageGlow-{mode}" cx="58%" cy="70%" r="28%">
      <stop offset="0%" stop-color="{t['sage']}" stop-opacity="{float(t['glow_op_2']) * 1.1:.3f}"/>
      <stop offset="100%" stop-color="{t['bg0']}" stop-opacity="0"/>
    </radialGradient>

    <linearGradient id="ridgeCopper-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['accent_lo']}" stop-opacity="0.35"/>
      <stop offset="38%" stop-color="{t['accent']}"/>
      <stop offset="68%" stop-color="{t['accent_hi']}"/>
      <stop offset="100%" stop-color="{t['brass']}" stop-opacity="0.45"/>
    </linearGradient>

    <linearGradient id="scanBeam-{mode}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="0"/>
      <stop offset="35%" stop-color="{t['accent_hi']}" stop-opacity="0.72"/>
      <stop offset="72%" stop-color="{t['accent']}" stop-opacity="0.48"/>
      <stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="scanTrail-{mode}" x1="100%" y1="0%" x2="0%" y2="0%">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
    </linearGradient>

    <linearGradient id="edgeGlint-{mode}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="0"/>
      <stop offset="38%" stop-color="{t['accent']}" stop-opacity="0.95"/>
      <stop offset="56%" stop-color="{t['brass']}" stop-opacity="0.9"/>
      <stop offset="72%" stop-color="{t['sage']}" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="{t['sage']}" stop-opacity="0"/>
    </linearGradient>

    <pattern id="hdots-{mode}" width="26" height="26" patternUnits="userSpaceOnUse">
      <rect x="1" y="1" width="1.4" height="1.4" fill="{t['dot']}" opacity="{t['dot_op']}"/>
    </pattern>
    <mask id="hdotsMask-{mode}">
      <radialGradient id="hdm-{mode}" cx="70%" cy="48%" r="54%">
        <stop offset="0%" stop-color="#ffffff" stop-opacity="1"/>
        <stop offset="68%" stop-color="#ffffff" stop-opacity="0.32"/>
        <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
      </radialGradient>
      <rect x="0" y="0" width="920" height="356" fill="url(#hdm-{mode})"/>
    </mask>

    <!-- Soft left edge fade so terrain melts seamlessly beside typography -->
    <mask id="terrainMask-{mode}">
      <linearGradient id="tmGrad-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#000000"/>
        <stop offset="48%" stop-color="#000000"/>
        <stop offset="58%" stop-color="#ffffff"/>
        <stop offset="97%" stop-color="#ffffff"/>
        <stop offset="100%" stop-color="#000000"/>
      </linearGradient>
      <rect x="0" y="0" width="920" height="356" fill="url(#tmGrad-{mode})"/>
    </mask>

    <clipPath id="hclip-{mode}">
      <rect x="1" y="1" width="918" height="354" rx="20"/>
    </clipPath>

    <style>
      .sans {{ font-family: {SANS}; }}
      .mono {{ font-family: {MONO}; }}

      .lidar-scan {{
        animation: sweepTerrain 9.5s cubic-bezier(0.42, 0, 0.58, 1) -4.2s infinite;
      }}
      @keyframes sweepTerrain {{
        0% {{ transform: translateX(486px); opacity: 0; }}
        10% {{ opacity: 0.9; }}
        90% {{ opacity: 0.9; }}
        100% {{ transform: translateX(904px); opacity: 0; }}
      }}

      .glint-edge {{
        stroke-dasharray: 240 2300;
        stroke-dashoffset: 2540;
        animation: edgeFlow 9.5s linear infinite;
      }}
      @keyframes edgeFlow {{
        to {{ stroke-dashoffset: 0; }}
      }}

      .rule-pulse {{
        animation: ruleBreath 3.6s ease-in-out infinite;
      }}
      @keyframes ruleBreath {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.48; }}
      }}
    </style>
  </defs>

  <g clip-path="url(#hclip-{mode})">
    <!-- Warm Matte Carbon / Archival Paper Canvas -->
    <rect x="0" y="0" width="920" height="356" fill="{t['bg0']}"/>
    <rect x="0" y="0" width="920" height="356" fill="url(#peakGlow-{mode})"/>
    <rect x="0" y="0" width="920" height="356" fill="url(#sageGlow-{mode})"/>
    <rect x="0" y="0" width="920" height="356" fill="url(#hdots-{mode})" mask="url(#hdotsMask-{mode})"/>

    <!-- Fine Top-Right Coordinate Frame -->
    <text x="876" y="34" class="mono" font-size="9.4" letter-spacing="1.2" text-anchor="end" fill="{t['text_3']}">ELEV // FIELD 01</text>
    <line x1="762" y1="42" x2="876" y2="42" stroke="{t['border']}" stroke-width="1"/>

    <!-- Right-Side Animated Perspective Topographic Ridge Surface -->
    <g mask="url(#terrainMask-{mode})">
      {terrain_svg}

      <!-- Sweeping Copper LiDAR Scan Beam -->
      <g class="lidar-scan">
        <rect x="-46" y="54" width="46" height="232" fill="url(#scanTrail-{mode})"/>
        <line x1="0" y1="54" x2="0" y2="286" stroke="url(#scanBeam-{mode})" stroke-width="1.2"/>
        <polygon points="0,286 -3.5,292 3.5,292" fill="{t['accent']}" opacity="0.9"/>
      </g>
    </g>

    <!-- Quiet Architectural Bottom Hairline -->
    <line x1="48" y1="298" x2="876" y2="298" stroke="{t['border_soft']}" stroke-width="1"/>

    <!-- Monumental Editorial Typography -->
    <g>
      <!-- Eyebrow: Crisp Copper Hairline Dash + Monospace Label -->
      <rect x="52" y="64" width="22" height="2" fill="{t['accent']}" class="rule-pulse"/>
      <text x="84" y="69" class="mono" font-size="11.2" font-weight="600" letter-spacing="2.4" fill="{t['accent']}">AI &amp; DATA SCIENCE</text>

      <!-- Name: Solid High-Contrast Ink + Copper Editorial Underline -->
      <text x="50" y="148" class="sans" font-size="54" font-weight="750" letter-spacing="-2.1" fill="{t['text_1']}">M. Dinesh Kumar</text>
      <rect x="52" y="164" width="54" height="2.4" fill="{t['accent']}"/>
      <rect x="112" y="164" width="14" height="2.4" fill="{t['sage']}" opacity="0.85"/>

      <!-- Positioning Copy -->
      <text x="52" y="206" class="sans" font-size="17.5" font-weight="400" fill="{t['text_2']}">Turning data into <tspan fill="{t['text_1']}" font-weight="600">intelligence</tspan>.</text>
      <text x="52" y="232" class="sans" font-size="17.5" font-weight="400" fill="{t['text_2']}">Building <tspan fill="{t['text_1']}" font-weight="600">systems that matter</tspan>.</text>

      <!-- Academic Metadata -->
      <text x="52" y="272" class="mono" font-size="11" letter-spacing="0.35" fill="{t['text_3']}">B.Tech · Amrita Vishwa Vidyapeetham · 2025–2029</text>

      <!-- Bottom Anchor Rail -->
      <text x="52" y="324" class="mono" font-size="10.2" letter-spacing="1.2" fill="{t['text_3']}">ETTIMADAI, COIMBATORE  ·  10.90°N 76.90°E</text>
      <text x="876" y="324" class="mono" font-size="10.2" letter-spacing="0.85" fill="{t['text_3']}" text-anchor="end">@maddeladineshkumar</text>
    </g>
  </g>

  <!-- Crisp Outer Hairline + Travelling Warm Specular Glint -->
  <rect x="1" y="1" width="918" height="354" rx="20" fill="none" stroke="{t['border']}" stroke-width="1.1"/>
  <rect x="1" y="1" width="918" height="354" rx="20" fill="none" stroke="url(#edgeGlint-{mode})" stroke-width="1.4" class="glint-edge"/>
</svg>
"""


def compute_activity(cal_json: dict) -> dict:
    cal = cal_json["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"][-53:]
    days = [d for w in weeks for d in w["contributionDays"]]
    active_days = sum(1 for d in days if d["contributionCount"] > 0)

    longest = cur = 0
    for d in days:
        if d["contributionCount"] > 0:
            cur += 1
            if cur > longest:
                longest = cur
        else:
            cur = 0

    best_day = max(days, key=lambda x: x["contributionCount"]) if days else {"date": "", "contributionCount": 0}
    weekly = [sum(day["contributionCount"] for day in w["contributionDays"]) for w in weeks]
    week_dates = [w["contributionDays"][0]["date"] if w["contributionDays"] else "" for w in weeks]

    return {
        "total": int(cal["totalContributions"]),
        "active_days": active_days,
        "longest_streak": longest,
        "best_day_count": int(best_day["contributionCount"]),
        "weekly": weekly,
        "week_dates": week_dates,
    }


def lang_slices(langs: dict[str, int], mode: str) -> list[tuple[str, float, str]]:
    if mode == "dark":
        palette = {
            "Python": "#E57A44",      # Signal Copper
            "TypeScript": "#6DA38D",  # Mineral Sage
            "JavaScript": "#DFBE8A",  # Warm Brass
            "HTML": "#C44D2D",        # Deep Vermilion
            "CSS": "#7FA2B8",         # Muted Steel
            "Java": "#D98C4A",        # Amber
            "TeX": "#8C877E",         # Stone
        }
        other_col = "#5E5A53"
    else:
        palette = {
            "Python": "#C85028",
            "TypeScript": "#2E6E58",
            "JavaScript": "#B38336",
            "HTML": "#A63A1F",
            "CSS": "#4A6F85",
            "Java": "#B3682C",
            "TeX": "#756F66",
        }
        other_col = "#9A9387"

    total = sum(langs.values()) or 1
    major = []
    other_bytes = 0
    for name, b in sorted(langs.items(), key=lambda kv: -kv[1]):
        pct = b * 100.0 / total
        if pct >= 1.5 and len(major) < 4:
            major.append((name, pct, palette.get(name, palette["CSS"])))
        else:
            other_bytes += b
    if other_bytes > 0:
        major.append(("Other", other_bytes * 100.0 / total, other_col))
    return major


def build_activity(stats: dict, langs: dict[str, int], updated_label: str, mode: str) -> str:
    t = tokens(mode)
    weekly = stats["weekly"]
    n = len(weekly)
    peak_w = max(weekly) or 1

    chart_x = 48
    chart_y = 104
    chart_w = 824
    chart_h = 104
    base_y = chart_y + chart_h

    pts = []
    for i, val in enumerate(weekly):
        x = chart_x + (i / max(n - 1, 1)) * chart_w
        y = base_y - (val / peak_w) * (chart_h - 10)
        pts.append((x, y))

    line_d = catmull_rom_path(pts)
    area_d = f"{line_d} L {pts[-1][0]:.2f} {base_y:.2f} L {pts[0][0]:.2f} {base_y:.2f} Z"

    # Subtle horizontal reference guides + baseline
    grids = []
    for frac in (0.5, 1.0):
        gy = base_y - frac * (chart_h - 10)
        grids.append(
            f'<line x1="{chart_x}" y1="{gy:.1f}" x2="{chart_x + chart_w}" y2="{gy:.1f}" '
            f'stroke="{t["border_soft"]}" stroke-width="1" stroke-dasharray="2 6"/>'
        )
    grids.append(
        f'<line x1="{chart_x}" y1="{base_y:.1f}" x2="{chart_x + chart_w}" y2="{base_y:.1f}" '
        f'stroke="{t["border"]}" stroke-width="1"/>'
    )

    # Month labels + subtle axis ticks
    months = []
    last_m = None
    last_i = -6
    for i, d_str in enumerate(stats["week_dates"]):
        if not d_str:
            continue
        d_obj = dt.date.fromisoformat(d_str)
        m_key = (d_obj.year, d_obj.month)
        if m_key != last_m and (i - last_i) >= 4:
            last_m = m_key
            last_i = i
            mx = chart_x + (i / max(n - 1, 1)) * chart_w
            months.append(
                f'<line x1="{mx:.1f}" y1="{base_y:.1f}" x2="{mx:.1f}" y2="{base_y + 4:.1f}" stroke="{t["border"]}" stroke-width="1"/>'
                f'<text x="{mx:.1f}" y="{base_y + 18}" class="mono" font-size="9.4" fill="{t["text_3"]}">{d_obj.strftime("%b")}</text>'
            )

    # Latest point live anchor
    lx, ly = pts[-1]

    # Top KPI row
    kpis = [
        (f"{stats['total']:,}", "contributions · 12m", t["text_1"]),
        (f"{stats['active_days']}", "active days", t["accent"]),
        (f"{stats['longest_streak']}d", "best streak", t["brass"]),
        (f"{stats['best_day_count']}", "peak day", t["sage"]),
    ]
    kpi_svg = []
    for i, (val, lbl, col) in enumerate(kpis):
        x = 48 + i * 196
        kpi_svg.append(
            f'<text x="{x}" y="52" class="sans" font-size="28" font-weight="750" letter-spacing="-0.8" fill="{col}">{val}</text>'
            f'<text x="{x}" y="70" class="mono" font-size="9.5" letter-spacing="0.9" fill="{t["text_3"]}">{lbl.upper()}</text>'
        )

    # Bottom language proportion hairline
    slices = lang_slices(langs, mode)
    bar_x, bar_y, bar_w, bar_h = 48, 240, 824, 4.5
    segs = []
    leg = []
    cur = bar_x
    for i, (name, pct, col) in enumerate(slices):
        w_px = max(pct / 100.0 * bar_w, 4.0)
        if i == len(slices) - 1:
            w_px = max(bar_x + bar_w - cur, 2.0)
        segs.append(f'<rect x="{cur:.2f}" y="{bar_y}" width="{w_px:.2f}" height="{bar_h}" fill="{col}"/>')
        cur += w_px
        gx = 48 + i * 142
        leg.append(
            f'<rect x="{gx}" y="257" width="6.5" height="6.5" rx="1.2" fill="{col}"/>'
            f'<text x="{gx + 12}" y="263.4" class="mono" font-size="9.8" fill="{t["text_2"]}">{name} <tspan fill="{t["text_3"]}">{pct:.1f}%</tspan></text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 282" width="920" height="282" role="img" aria-label="Contribution momentum and activity curve">
  <title>Contribution Activity — {stats['total']} contributions</title>
  <defs>
    <linearGradient id="abg-{mode}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['bg0']}"/>
      <stop offset="100%" stop-color="{t['bg1']}"/>
    </linearGradient>
    <linearGradient id="lineGrad-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['accent_lo']}" stop-opacity="0.55"/>
      <stop offset="46%" stop-color="{t['accent']}"/>
      <stop offset="78%" stop-color="{t['brass']}"/>
      <stop offset="100%" stop-color="{t['sage']}"/>
    </linearGradient>
    <linearGradient id="areaGrad-{mode}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="{t['curve_fill_op']}"/>
      <stop offset="60%" stop-color="{t['brass']}" stop-opacity="{float(t['curve_fill_op']) * 0.25:.3f}"/>
      <stop offset="100%" stop-color="{t['bg0']}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="chartClip-{mode}">
      <rect x="{chart_x - 2}" y="{chart_y - 12}" width="{chart_w + 4}" height="{chart_h + 12}"/>
    </clipPath>
    <clipPath id="barClip-{mode}">
      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="2.25"/>
    </clipPath>
    <style>
      .sans {{ font-family: {SANS}; }}
      .mono {{ font-family: {MONO}; }}
      .pulse-now {{
        transform-origin: {lx:.2f}px {ly:.2f}px;
        animation: nowPing 2.4s ease-in-out infinite;
      }}
      @keyframes nowPing {{
        0%, 100% {{ transform: scale(1); opacity: 0.72; }}
        50% {{ transform: scale(2.2); opacity: 0; }}
      }}
    </style>
  </defs>

  <rect x="1" y="1" width="918" height="280" rx="20" fill="url(#abg-{mode})" stroke="{t['border']}" stroke-width="1.1"/>

  <!-- Top Minimal Metrics -->
  {''.join(kpi_svg)}
  <text x="872" y="50" class="mono" font-size="9.4" letter-spacing="1.1" text-anchor="end" fill="{t['text_3']}">WEEKLY MOMENTUM</text>
  <text x="872" y="66" class="mono" font-size="9.2" text-anchor="end" fill="{t['text_3']}">{updated_label}</text>

  <!-- Subtle Horizontal Guides -->
  {''.join(grids)}

  <!-- Smooth Cubic Area Curve + Copper-to-Sage Line -->
  <g clip-path="url(#chartClip-{mode})">
    <path d="{area_d}" fill="url(#areaGrad-{mode})"/>
    <path id="curve-{mode}" d="{line_d}" fill="none" stroke="url(#lineGrad-{mode})" stroke-width="2.25" stroke-linecap="round" stroke-linejoin="round"/>
    <!-- Travelling Signal Comet Along Real Activity Curve -->
    <circle r="7.2" fill="{t['comet_glow']}" opacity="0.26">
      <animateMotion dur="7.2s" repeatCount="indefinite" rotate="auto">
        <mpath href="#curve-{mode}"/>
      </animateMotion>
    </circle>
    <circle r="2.8" fill="{t['comet_core']}">
      <animateMotion dur="7.2s" repeatCount="indefinite" rotate="auto">
        <mpath href="#curve-{mode}"/>
      </animateMotion>
    </circle>
  </g>

  <!-- Latest Week Live Anchor -->
  <circle cx="{lx:.2f}" cy="{ly:.2f}" r="5" fill="none" stroke="{t['sage']}" stroke-width="1.4" class="pulse-now"/>
  <circle cx="{lx:.2f}" cy="{ly:.2f}" r="3.6" fill="{t['sage']}" stroke="{t['bg0']}" stroke-width="1.4"/>

  <!-- Month Labels -->
  {''.join(months)}

  <!-- Bottom Language Proportion Hairline -->
  <g clip-path="url(#barClip-{mode})">
    <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" fill="{t['surface']}"/>
    {''.join(segs)}
  </g>
  {''.join(leg)}
  <text x="872" y="263.4" class="mono" font-size="9.0" letter-spacing="0.8" text-anchor="end" fill="{t['text_3']}">BY SOURCE BYTES</text>
</svg>
"""


def build_portfolio(mode: str) -> str:
    t = tokens(mode)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 74" width="920" height="74" role="img" aria-label="Portfolio — mdinesh.online">
  <title>mdinesh.online</title>
  <defs>
    <linearGradient id="pbg-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['bg0']}"/>
      <stop offset="50%" stop-color="{t['bg1']}"/>
      <stop offset="100%" stop-color="{t['bg0']}"/>
    </linearGradient>
    <linearGradient id="pglint-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t['accent_hi']}" stop-opacity="0.92"/>
      <stop offset="100%" stop-color="{t['sage']}" stop-opacity="0"/>
    </linearGradient>
    <style>
      .sans {{ font-family: {SANS}; }}
      .mono {{ font-family: {MONO}; }}
      .p-arrow {{ animation: nudge 2.6s ease-in-out infinite; }}
      @keyframes nudge {{
        0%, 100% {{ transform: translate(0, 0); }}
        50% {{ transform: translate(3.5px, -2.5px); }}
      }}
      .p-glint {{
        stroke-dasharray: 180 1820;
        stroke-dashoffset: 2000;
        animation: pSlide 8.5s linear infinite;
      }}
      @keyframes pSlide {{
        to {{ stroke-dashoffset: 0; }}
      }}
    </style>
  </defs>

  <rect x="1" y="1" width="918" height="72" rx="18" fill="url(#pbg-{mode})" stroke="{t['border']}" stroke-width="1.1"/>
  <rect x="1" y="1" width="918" height="72" rx="18" fill="none" stroke="url(#pglint-{mode})" stroke-width="1.35" class="p-glint"/>

  <text x="36" y="41" class="mono" font-size="10" letter-spacing="1.8" fill="{t['text_3']}">PORTFOLIO</text>
  <line x1="128" y1="26" x2="128" y2="48" stroke="{t['border']}" stroke-width="1"/>
  <text x="150" y="42.5" class="sans" font-size="17" font-weight="600" fill="{t['text_1']}">mdinesh.online</text>

  <text x="844" y="41.5" class="mono" font-size="11.2" font-weight="500" letter-spacing="0.8" text-anchor="end" fill="{t['accent']}">Explore</text>
  <g class="p-arrow">
    <line x1="860" y1="43" x2="872" y2="31" stroke="{t['sage']}" stroke-width="1.8" stroke-linecap="round"/>
    <polyline points="864 31 872 31 872 39" fill="none" stroke="{t['sage']}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
</svg>
"""


def main():
    cal_json, langs, updated_label = load_data()
    stats = compute_activity(cal_json)
    print(
        f"Activity: total={stats['total']}, active={stats['active_days']}, "
        f"streak={stats['longest_streak']}d, peak={stats['best_day_count']}, label={updated_label}"
    )
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for mode in ("dark", "light"):
        (ASSETS_DIR / f"hero-{mode}.svg").write_text(build_hero(mode), encoding="utf-8")
        (ASSETS_DIR / f"activity-{mode}.svg").write_text(build_activity(stats, langs, updated_label, mode), encoding="utf-8")
        (ASSETS_DIR / f"portfolio-{mode}.svg").write_text(build_portfolio(mode), encoding="utf-8")
        print(f"Generated v3 {mode} SVGs.")


if __name__ == "__main__":
    main()

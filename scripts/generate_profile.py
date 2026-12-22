#!/usr/bin/env python3
"""Generate Molten Obsidian v2 animated GitHub profile SVGs (dark + light pairs).

Produces:
  - assets/hero-dark.svg, assets/hero-light.svg
  - assets/activity-dark.svg, assets/activity-light.svg
  - assets/portfolio-dark.svg, assets/portfolio-light.svg

When GH_STATS_TOKEN is provided (e.g. in GitHub Actions), refreshes real public +
private contribution data and language byte ratios live from GitHub API.
"""

from __future__ import annotations

import datetime as dt
import json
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
            "User-Agent": "maddeladineshkumar-profile-v2",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_languages(token: str) -> dict[str, int]:
    req = urllib.request.Request(
        "https://api.github.com/user/repos?per_page=100&affiliation=owner&type=all",
        headers={
            "Authorization": f"bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "maddeladineshkumar-profile-v2",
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
                "User-Agent": "maddeladineshkumar-profile-v2",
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
        days = [d for w in cached_cal["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
        updated_label = f"synced {days[-1]['date']}" if days else "snapshot"

    return cached_cal, cached_langs, updated_label


def tokens(mode: str) -> dict:
    if mode == "dark":
        return {
            "bg0": "#07050D",
            "bg1": "#0C0918",
            "bg2": "#06040A",
            "surface": "#120E20",
            "border": "#241E3B",
            "border_soft": "#19142B",
            "text_1": "#FFFFFF",
            "text_2": "#A7A0BD",
            "text_3": "#6F6888",
            "violet": "#A855F7",
            "violet_soft": "#C084FC",
            "indigo": "#6366F1",
            "cyan": "#38BDF8",
            "emerald": "#34D399",
            "magenta": "#E879F9",
            "aura_op_1": "0.34",
            "aura_op_2": "0.24",
            "aura_op_3": "0.18",
            "grid_dot": "#31284F",
            "grid_dot_op": "0.45",
            "ring_faint": "rgba(192,132,252,0.22)",
            "ring_cyan": "rgba(56,189,248,0.28)",
            "curve_fill_top": "#A855F7",
            "curve_fill_mid": "#38BDF8",
            "curve_fill_op": "0.32",
            "comet_core": "#FFFFFF",
            "comet_glow": "#34D399",
            "pill_bg": "rgba(192,132,252,0.10)",
            "pill_border": "rgba(192,132,252,0.28)",
        }
    return {
        "bg0": "#FFFFFF",
        "bg1": "#F6F3FD",
        "bg2": "#FAF8FE",
        "surface": "#EFEAF9",
        "border": "#DDD5F0",
        "border_soft": "#EBE5F7",
        "text_1": "#0E0B1A",
        "text_2": "#4A4361",
        "text_3": "#7C7494",
        "violet": "#7C3AED",
        "violet_soft": "#6D28D9",
        "indigo": "#4F46E5",
        "cyan": "#0284C7",
        "emerald": "#059669",
        "magenta": "#C026D3",
        "aura_op_1": "0.16",
        "aura_op_2": "0.12",
        "aura_op_3": "0.09",
        "grid_dot": "#C7BCE3",
        "grid_dot_op": "0.55",
        "ring_faint": "rgba(124,58,237,0.20)",
        "ring_cyan": "rgba(2,132,199,0.24)",
        "curve_fill_top": "#7C3AED",
        "curve_fill_mid": "#0284C7",
        "curve_fill_op": "0.18",
        "comet_core": "#FFFFFF",
        "comet_glow": "#059669",
        "pill_bg": "rgba(124,58,237,0.07)",
        "pill_border": "rgba(124,58,237,0.22)",
    }


def build_hero(mode: str) -> str:
    t = tokens(mode)
    # Center of kinetic molten-metal orbital sculpture on the right
    cx, cy = 708, 178

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 356" width="920" height="356" role="img" aria-label="M. Dinesh Kumar — AI and Data Science">
  <title>M. Dinesh Kumar — AI &amp; Data Science</title>
  <defs>
    <linearGradient id="hbg-{mode}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bg0']}"/>
      <stop offset="55%" stop-color="{t['bg1']}"/>
      <stop offset="100%" stop-color="{t['bg2']}"/>
    </linearGradient>

    <!-- Drifting Molten-Metal Aurora Orbs -->
    <radialGradient id="aura1-{mode}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['violet']}" stop-opacity="{t['aura_op_1']}"/>
      <stop offset="55%" stop-color="{t['indigo']}" stop-opacity="{float(t['aura_op_1'])*0.35:.3f}"/>
      <stop offset="100%" stop-color="{t['violet']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="aura2-{mode}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['cyan']}" stop-opacity="{t['aura_op_2']}"/>
      <stop offset="60%" stop-color="{t['indigo']}" stop-opacity="{float(t['aura_op_2'])*0.25:.3f}"/>
      <stop offset="100%" stop-color="{t['cyan']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="aura3-{mode}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['magenta']}" stop-opacity="{t['aura_op_3']}"/>
      <stop offset="65%" stop-color="{t['violet']}" stop-opacity="0"/>
    </radialGradient>

    <!-- Liquid-Metal Core Sphere -->
    <radialGradient id="orbCore-{mode}" cx="36%" cy="32%" r="66%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.92"/>
      <stop offset="22%" stop-color="{t['violet_soft']}" stop-opacity="0.95"/>
      <stop offset="58%" stop-color="{t['indigo']}" stop-opacity="0.82"/>
      <stop offset="86%" stop-color="{t['cyan']}" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="{t['bg0']}" stop-opacity="0"/>
    </radialGradient>

    <linearGradient id="ringSilk1-{mode}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['violet_soft']}" stop-opacity="0"/>
      <stop offset="28%" stop-color="{t['violet_soft']}" stop-opacity="0.95"/>
      <stop offset="65%" stop-color="{t['cyan']}" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="{t['emerald']}" stop-opacity="0.1"/>
    </linearGradient>
    <linearGradient id="ringSilk2-{mode}" x1="100%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t['emerald']}" stop-opacity="0.08"/>
      <stop offset="45%" stop-color="{t['cyan']}" stop-opacity="0.85"/>
      <stop offset="78%" stop-color="{t['magenta']}" stop-opacity="0.78"/>
      <stop offset="100%" stop-color="{t['violet']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="ribbon-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['violet']}" stop-opacity="0"/>
      <stop offset="30%" stop-color="{t['violet_soft']}" stop-opacity="0.42"/>
      <stop offset="65%" stop-color="{t['cyan']}" stop-opacity="0.48"/>
      <stop offset="100%" stop-color="{t['emerald']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="nameFill-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['text_1']}"/>
      <stop offset="66%" stop-color="{t['text_1']}"/>
      <stop offset="100%" stop-color="{t['violet_soft']}"/>
    </linearGradient>
    <linearGradient id="edgeGlint-{mode}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['violet_soft']}" stop-opacity="0"/>
      <stop offset="42%" stop-color="{t['violet_soft']}" stop-opacity="0.95"/>
      <stop offset="56%" stop-color="{t['cyan']}" stop-opacity="0.95"/>
      <stop offset="70%" stop-color="{t['emerald']}" stop-opacity="0.5"/>
      <stop offset="100%" stop-color="{t['emerald']}" stop-opacity="0"/>
    </linearGradient>

    <pattern id="hdots-{mode}" width="28" height="28" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.85" fill="{t['grid_dot']}" opacity="{t['grid_dot_op']}"/>
    </pattern>
    <mask id="hdotsMask-{mode}">
      <radialGradient id="hdm-{mode}" cx="72%" cy="48%" r="58%">
        <stop offset="0%" stop-color="#ffffff" stop-opacity="1"/>
        <stop offset="65%" stop-color="#ffffff" stop-opacity="0.35"/>
        <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
      </radialGradient>
      <rect x="0" y="0" width="920" height="356" fill="url(#hdm-{mode})"/>
    </mask>
    <clipPath id="hclip-{mode}">
      <rect x="1" y="1" width="918" height="354" rx="22"/>
    </clipPath>

    <style>
      .sans {{ font-family: {SANS}; }}
      .mono {{ font-family: {MONO}; }}

      .drift-a {{ animation: driftA 16s ease-in-out infinite; }}
      .drift-b {{ animation: driftB 19s ease-in-out infinite; }}
      .drift-c {{ animation: driftC 14s ease-in-out infinite; }}
      @keyframes driftA {{
        0%, 100% {{ transform: translate(0px, 0px) scale(1); }}
        50% {{ transform: translate(-26px, 18px) scale(1.12); }}
      }}
      @keyframes driftB {{
        0%, 100% {{ transform: translate(0px, 0px) scale(1.04); }}
        50% {{ transform: translate(30px, -22px) scale(0.92); }}
      }}
      @keyframes driftC {{
        0%, 100% {{ transform: translate(0px, 0px); opacity: 0.7; }}
        50% {{ transform: translate(18px, 14px); opacity: 1; }}
      }}

      .orb-breathe {{
        transform-origin: {cx}px {cy}px;
        animation: orbPulse 6s ease-in-out infinite;
      }}
      @keyframes orbPulse {{
        0%, 100% {{ transform: scale(0.94); opacity: 0.9; }}
        50% {{ transform: scale(1.06); opacity: 1; }}
      }}

      .ring-a {{
        transform-origin: {cx}px {cy}px;
        animation: rotCW 18s linear infinite;
      }}
      .ring-b {{
        transform-origin: {cx}px {cy}px;
        animation: rotCCW 23s linear infinite;
      }}
      .ring-c {{
        transform-origin: {cx}px {cy}px;
        animation: rotCW 31s linear infinite;
      }}
      @keyframes rotCW {{
        from {{ transform: rotate(0deg); }}
        to {{ transform: rotate(360deg); }}
      }}
      @keyframes rotCCW {{
        from {{ transform: rotate(360deg); }}
        to {{ transform: rotate(0deg); }}
      }}

      .wave-drift-1 {{
        animation: waveX1 9s ease-in-out infinite;
      }}
      .wave-drift-2 {{
        animation: waveX2 12s ease-in-out infinite;
      }}
      @keyframes waveX1 {{
        0%, 100% {{ transform: translateX(0px); }}
        50% {{ transform: translateX(-28px); }}
      }}
      @keyframes waveX2 {{
        0%, 100% {{ transform: translateX(0px); }}
        50% {{ transform: translateX(24px); }}
      }}

      .glint-edge {{
        stroke-dasharray: 260 2280;
        stroke-dashoffset: 2540;
        animation: edgeFlow 8.5s linear infinite;
      }}
      @keyframes edgeFlow {{
        to {{ stroke-dashoffset: 0; }}
      }}

      .live-glow {{
        transform-origin: 60px 66px;
        animation: ping 2.6s ease-in-out infinite;
      }}
      @keyframes ping {{
        0%, 100% {{ opacity: 1; transform: scale(1); }}
        50% {{ opacity: 0.3; transform: scale(1.7); }}
      }}
    </style>
  </defs>

  <g clip-path="url(#hclip-{mode})">
    <!-- Deep Molten Obsidian Canvas -->
    <rect x="0" y="0" width="920" height="356" fill="url(#hbg-{mode})"/>

    <!-- Layered Drifting Aurora Orbs -->
    <circle cx="710" cy="170" r="245" fill="url(#aura1-{mode})" class="drift-a"/>
    <circle cx="520" cy="260" r="210" fill="url(#aura2-{mode})" class="drift-b"/>
    <circle cx="140" cy="60" r="190" fill="url(#aura3-{mode})" class="drift-c"/>

    <!-- Subtle Perspective Dot Field -->
    <rect x="0" y="0" width="920" height="356" fill="url(#hdots-{mode})" mask="url(#hdotsMask-{mode})"/>

    <!-- Flowing Harmonic Liquid-Silk Energy Ribbons across Bottom -->
    <g opacity="0.72">
      <path d="M -40 318 Q 160 262 340 306 T 720 278 T 980 302" fill="none" stroke="url(#ribbon-{mode})" stroke-width="1.6" class="wave-drift-1"/>
      <path d="M -40 330 Q 200 284 410 318 T 780 292 T 980 322" fill="none" stroke="url(#ribbon-{mode})" stroke-width="1.1" opacity="0.65" class="wave-drift-2"/>
    </g>

    <!-- Right-side Kinetic Liquid-Metal Orbital Sculpture -->
    <g>
      <!-- Outer faint halo -->
      <circle cx="{cx}" cy="{cy}" r="128" fill="none" stroke="{t['ring_faint']}" stroke-width="0.8"/>

      <!-- Inclined Orbit Plane 1 + Travelling Luminous Node -->
      <g transform="rotate(-24 {cx} {cy})">
        <ellipse cx="{cx}" cy="{cy}" rx="126" ry="44" fill="none" stroke="url(#ringSilk1-{mode})" stroke-width="1.8"/>
        <circle r="3.8" fill="{t['cyan']}">
          <animateMotion dur="7.2s" repeatCount="indefinite"
            path="M {cx - 126},{cy} a 126,44 0 1,0 252,0 a 126,44 0 1,0 -252,0"/>
        </circle>
        <circle r="7.5" fill="{t['cyan']}" opacity="0.22">
          <animateMotion dur="7.2s" repeatCount="indefinite"
            path="M {cx - 126},{cy} a 126,44 0 1,0 252,0 a 126,44 0 1,0 -252,0"/>
        </circle>
      </g>

      <!-- Inclined Orbit Plane 2 + Travelling Emerald Node -->
      <g transform="rotate(34 {cx} {cy})">
        <ellipse cx="{cx}" cy="{cy}" rx="112" ry="38" fill="none" stroke="url(#ringSilk2-{mode})" stroke-width="1.5"/>
        <circle r="3.2" fill="{t['emerald']}">
          <animateMotion dur="9.4s" repeatCount="indefinite"
            path="M {cx + 112},{cy} a 112,38 0 1,1 -224,0 a 112,38 0 1,1 224,0"/>
        </circle>
      </g>

      <!-- Inclined Orbit Plane 3 (Slow Equatorial Ring) -->
      <g transform="rotate(-4 {cx} {cy})">
        <ellipse cx="{cx}" cy="{cy}" rx="94" ry="26" fill="none" stroke="{t['ring_cyan']}" stroke-width="1.1" stroke-dasharray="6 7"/>
      </g>

      <!-- Counter-Rotating Precision Inner Arcs -->
      <g class="ring-a">
        <path d="M {cx} {cy - 68} A 68 68 0 0 1 {cx + 68} {cy}" fill="none" stroke="{t['violet_soft']}" stroke-width="2" stroke-linecap="round" opacity="0.88"/>
        <path d="M {cx} {cy + 68} A 68 68 0 0 1 {cx - 68} {cy}" fill="none" stroke="{t['cyan']}" stroke-width="1.6" stroke-linecap="round" opacity="0.68"/>
      </g>
      <g class="ring-b">
        <path d="M {cx - 56} {cy} A 56 56 0 0 1 {cx} {cy - 56}" fill="none" stroke="{t['emerald']}" stroke-width="1.5" stroke-linecap="round" opacity="0.72"/>
        <circle cx="{cx + 56}" cy="{cy}" r="2.6" fill="{t['violet_soft']}" opacity="0.9"/>
      </g>

      <!-- Floating ambient starlight specks -->
      <g class="ring-c" opacity="0.7">
        <circle cx="{cx + 102}" cy="{cy - 64}" r="1.6" fill="{t['text_1']}"/>
        <circle cx="{cx - 94}" cy="{cy + 70}" r="1.5" fill="{t['violet_soft']}"/>
        <circle cx="{cx - 108}" cy="{cy - 44}" r="1.3" fill="{t['cyan']}"/>
        <circle cx="{cx + 88}" cy="{cy + 78}" r="1.4" fill="{t['emerald']}"/>
      </g>

      <!-- Breathing Molten-Metal Core Sphere -->
      <g class="orb-breathe">
        <circle cx="{cx}" cy="{cy}" r="42" fill="url(#orbCore-{mode})"/>
        <circle cx="{cx}" cy="{cy}" r="28" fill="none" stroke="#FFFFFF" stroke-opacity="0.24" stroke-width="0.9"/>
      </g>
    </g>

    <!-- Monumental Editorial Typography (100% opaque immediately) -->
    <g>
      <!-- Eyebrow -->
      <circle cx="60" cy="66" r="3.4" fill="{t['violet_soft']}" class="live-glow"/>
      <circle cx="60" cy="66" r="3.4" fill="{t['violet_soft']}"/>
      <text x="74" y="70" class="mono" font-size="11.5" font-weight="600" letter-spacing="2.4" fill="{t['violet_soft']}">AI &amp; DATA SCIENCE</text>

      <!-- Name -->
      <text x="56" y="156" class="sans" font-size="56" font-weight="800" letter-spacing="-2.0" fill="url(#nameFill-{mode})">M. Dinesh Kumar</text>

      <!-- Positioning Line -->
      <text x="58" y="200" class="sans" font-size="18.5" font-weight="400" fill="{t['text_2']}">Turning data into <tspan fill="{t['text_1']}" font-weight="650">intelligence</tspan>.</text>
      <text x="58" y="227" class="sans" font-size="18.5" font-weight="400" fill="{t['text_2']}">Building <tspan fill="{t['text_1']}" font-weight="650">systems that matter</tspan>.</text>

      <!-- Clean Metadata Line -->
      <text x="58" y="272" class="mono" font-size="11.5" letter-spacing="0.4" fill="{t['text_3']}">B.Tech · Amrita Vishwa Vidyapeetham · 2025–2029</text>

      <!-- Quiet Bottom Anchor Rail -->
      <text x="58" y="322" class="mono" font-size="10.2" letter-spacing="1.2" fill="{t['text_3']}">ETTIMADAI, COIMBATORE  ·  10.90°N 76.90°E</text>
      <text x="862" y="322" class="mono" font-size="10.2" letter-spacing="0.9" fill="{t['text_3']}" text-anchor="end">@maddeladineshkumar</text>
    </g>
  </g>

  <!-- Ultra-fine Outer Hairline + Travelling Light Glint -->
  <rect x="1" y="1" width="918" height="354" rx="22" fill="none" stroke="{t['border']}" stroke-width="1.1"/>
  <rect x="1" y="1" width="918" height="354" rx="22" fill="none" stroke="url(#edgeGlint-{mode})" stroke-width="1.5" class="glint-edge"/>
</svg>
"""


def catmull_rom_path(points: list[tuple[float, float]]) -> str:
    """Convert polyline points into a smooth SVG cubic Bezier spline."""
    if len(points) < 2:
        return ""
    d = [f"M {points[0][0]:.2f} {points[0][1]:.2f}"]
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
        d.append(f"C {cp1x:.2f} {cp1y:.2f}, {cp2x:.2f} {cp2y:.2f}, {p2[0]:.2f} {p2[1]:.2f}")
    return " ".join(d)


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


def lang_slices(langs: dict[str, int]) -> list[tuple[str, float, str]]:
    palette = {
        "Python": "#A855F7",
        "TypeScript": "#38BDF8",
        "JavaScript": "#FBBF24",
        "HTML": "#F472B6",
        "CSS": "#34D399",
        "Java": "#FB923C",
        "TeX": "#94A3B8",
    }
    total = sum(langs.values()) or 1
    major = []
    other_bytes = 0
    for name, b in sorted(langs.items(), key=lambda kv: -kv[1]):
        pct = b * 100.0 / total
        if pct >= 1.5 and len(major) < 4:
            major.append((name, pct, palette.get(name, "#818CF8")))
        else:
            other_bytes += b
    if other_bytes > 0:
        major.append(("Other", other_bytes * 100.0 / total, "#64748B"))
    return major


def build_activity(stats: dict, langs: dict[str, int], updated_label: str, mode: str) -> str:
    t = tokens(mode)
    weekly = stats["weekly"]
    n = len(weekly)
    peak_w = max(weekly) or 1

    # Chart bounds inside 920×278 canvas
    chart_x = 46
    chart_y = 104
    chart_w = 828
    chart_h = 104
    base_y = chart_y + chart_h

    # Lightly clamp spline overshoot by keeping y within [chart_y, base_y]
    pts = []
    for i, val in enumerate(weekly):
        x = chart_x + (i / max(n - 1, 1)) * chart_w
        y = base_y - (val / peak_w) * (chart_h - 10)
        pts.append((x, y))

    # Build smooth spline (clamping vertical control points cleanly above baseline in area clip!)
    line_d = catmull_rom_path(pts)
    area_d = f"{line_d} L {pts[-1][0]:.2f} {base_y:.2f} L {pts[0][0]:.2f} {base_y:.2f} Z"

    # Subtle horizontal gridlines (25%, 50%, 75%, 100%)
    grids = []
    for frac in (0.0, 0.5, 1.0):
        gy = base_y - frac * (chart_h - 10)
        grids.append(f'<line x1="{chart_x}" y1="{gy:.1f}" x2="{chart_x + chart_w}" y2="{gy:.1f}" stroke="{t["border_soft"]}" stroke-width="1" stroke-dasharray="2 6"/>')

    # Month labels spaced cleanly along x axis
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
            months.append(f'<text x="{mx:.1f}" y="{base_y + 18}" class="mono" font-size="9.4" fill="{t["text_3"]}">{d_obj.strftime("%b")}</text>')

    # Latest point live pulse marker
    lx, ly = pts[-1]

    # Top KPI row (whisper-quiet minimal editorial typography)
    kpis = [
        (f"{stats['total']:,}", "contributions · 12m", t["text_1"]),
        (f"{stats['active_days']}", "active days", t["violet_soft"]),
        (f"{stats['longest_streak']}d", "best streak", t["cyan"]),
        (f"{stats['best_day_count']}", "peak day", t["emerald"]),
    ]
    kpi_svg = []
    for i, (val, lbl, col) in enumerate(kpis):
        x = 46 + i * 204
        kpi_svg.append(
            f'<text x="{x}" y="52" class="sans" font-size="28" font-weight="750" letter-spacing="-0.8" fill="{col}">{val}</text>'
            f'<text x="{x}" y="70" class="mono" font-size="9.6" letter-spacing="0.8" fill="{t["text_3"]}">{lbl.upper()}</text>'
        )

    # Language thin proportion hairline at bottom
    slices = lang_slices(langs)
    bar_x, bar_y, bar_w, bar_h = 46, 240, 828, 4.5
    segs = []
    leg = []
    cur = bar_x
    for i, (name, pct, col) in enumerate(slices):
        w_px = max(pct / 100.0 * bar_w, 4.0)
        if i == len(slices) - 1:
            w_px = max(bar_x + bar_w - cur, 2.0)
        segs.append(f'<rect x="{cur:.2f}" y="{bar_y}" width="{w_px:.2f}" height="{bar_h}" fill="{col}"/>')
        cur += w_px
        gx = 46 + i * 138
        leg.append(
            f'<circle cx="{gx + 3.5}" cy="260" r="2.8" fill="{col}"/>'
            f'<text x="{gx + 11}" y="263.2" class="mono" font-size="9.8" fill="{t["text_2"]}">{name} <tspan fill="{t["text_3"]}">{pct:.1f}%</tspan></text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 282" width="920" height="282" role="img" aria-label="Contribution momentum and activity curve">
  <title>Contribution Activity — {stats['total']} contributions</title>
  <defs>
    <linearGradient id="abg-{mode}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['bg0']}"/>
      <stop offset="100%" stop-color="{t['bg1']}"/>
    </linearGradient>
    <linearGradient id="lineGrad-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['indigo']}" stop-opacity="0.5"/>
      <stop offset="48%" stop-color="{t['violet_soft']}"/>
      <stop offset="82%" stop-color="{t['cyan']}"/>
      <stop offset="100%" stop-color="{t['emerald']}"/>
    </linearGradient>
    <linearGradient id="areaGrad-{mode}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t['curve_fill_top']}" stop-opacity="{t['curve_fill_op']}"/>
      <stop offset="55%" stop-color="{t['curve_fill_mid']}" stop-opacity="{float(t['curve_fill_op'])*0.32:.3f}"/>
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
        0%, 100% {{ transform: scale(1); opacity: 0.7; }}
        50% {{ transform: scale(2.2); opacity: 0; }}
      }}
    </style>
  </defs>

  <rect x="1" y="1" width="918" height="280" rx="20" fill="url(#abg-{mode})" stroke="{t['border']}" stroke-width="1.1"/>

  <!-- Top Minimal Metrics -->
  {''.join(kpi_svg)}
  <text x="874" y="50" class="mono" font-size="9.5" letter-spacing="1.0" text-anchor="end" fill="{t['text_3']}">WEEKLY MOMENTUM</text>
  <text x="874" y="66" class="mono" font-size="9.2" text-anchor="end" fill="{t['text_3']}">{updated_label}</text>

  <!-- Subtle Horizontal Guides -->
  {''.join(grids)}

  <!-- Smooth Cubic Area Curve + Glowing Line -->
  <g clip-path="url(#chartClip-{mode})">
    <path d="{area_d}" fill="url(#areaGrad-{mode})"/>
    <path id="curve-{mode}" d="{line_d}" fill="none" stroke="url(#lineGrad-{mode})" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
    <!-- Travelling Light Comet Riding the Real Contribution Curve -->
    <circle r="7.5" fill="{t['comet_glow']}" opacity="0.28">
      <animateMotion dur="6.8s" repeatCount="indefinite" rotate="auto">
        <mpath href="#curve-{mode}"/>
      </animateMotion>
    </circle>
    <circle r="3" fill="{t['comet_core']}">
      <animateMotion dur="6.8s" repeatCount="indefinite" rotate="auto">
        <mpath href="#curve-{mode}"/>
      </animateMotion>
    </circle>
  </g>

  <!-- Latest Week Live Anchor Dot -->
  <circle cx="{lx:.2f}" cy="{ly:.2f}" r="5" fill="none" stroke="{t['emerald']}" stroke-width="1.4" class="pulse-now"/>
  <circle cx="{lx:.2f}" cy="{ly:.2f}" r="3.8" fill="{t['emerald']}" stroke="{t['bg0']}" stroke-width="1.4"/>

  <!-- Month Labels -->
  {''.join(months)}

  <!-- Quiet Bottom Language Hairline -->
  <g clip-path="url(#barClip-{mode})">
    <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" fill="{t['surface']}"/>
    {''.join(segs)}
  </g>
  {''.join(leg)}
</svg>
"""


def build_portfolio(mode: str) -> str:
    t = tokens(mode)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 76" width="920" height="76" role="img" aria-label="Portfolio — itsdinesh.online">
  <title>itsdinesh.online</title>
  <defs>
    <linearGradient id="pbg-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['bg0']}"/>
      <stop offset="50%" stop-color="{t['bg1']}"/>
      <stop offset="100%" stop-color="{t['bg0']}"/>
    </linearGradient>
    <linearGradient id="pglint-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['violet_soft']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t['cyan']}" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="{t['emerald']}" stop-opacity="0"/>
    </linearGradient>
    <style>
      .sans {{ font-family: {SANS}; }}
      .mono {{ font-family: {MONO}; }}
      .p-arrow {{ animation: nudge 2.5s ease-in-out infinite; }}
      @keyframes nudge {{
        0%, 100% {{ transform: translate(0, 0); }}
        50% {{ transform: translate(3.5px, -2.5px); }}
      }}
      .p-glint {{
        stroke-dasharray: 180 1820;
        stroke-dashoffset: 2000;
        animation: pSlide 8s linear infinite;
      }}
      @keyframes pSlide {{
        to {{ stroke-dashoffset: 0; }}
      }}
    </style>
  </defs>

  <rect x="1" y="1" width="918" height="74" rx="18" fill="url(#pbg-{mode})" stroke="{t['border']}" stroke-width="1.1"/>
  <rect x="1" y="1" width="918" height="74" rx="18" fill="none" stroke="url(#pglint-{mode})" stroke-width="1.4" class="p-glint"/>

  <text x="36" y="42" class="mono" font-size="10.2" letter-spacing="1.6" fill="{t['text_3']}">PORTFOLIO</text>
  <line x1="126" y1="27" x2="126" y2="49" stroke="{t['border']}" stroke-width="1"/>
  <text x="148" y="43.5" class="sans" font-size="17" font-weight="600" fill="{t['text_1']}">itsdinesh.online</text>

  <text x="844" y="42.5" class="mono" font-size="11.5" font-weight="500" letter-spacing="0.6" text-anchor="end" fill="{t['violet_soft']}">Explore</text>
  <g class="p-arrow">
    <line x1="860" y1="44" x2="872" y2="32" stroke="{t['cyan']}" stroke-width="1.8" stroke-linecap="round"/>
    <polyline points="864 32 872 32 872 40" fill="none" stroke="{t['cyan']}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
</svg>
"""


def main():
    cal_json, langs, updated_label = load_data()
    stats = compute_activity(cal_json)
    print(f"Activity: total={stats['total']}, active={stats['active_days']}, streak={stats['longest_streak']}d, peak={stats['best_day_count']}, label={updated_label}")
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for mode in ("dark", "light"):
        (ASSETS_DIR / f"hero-{mode}.svg").write_text(build_hero(mode), encoding="utf-8")
        (ASSETS_DIR / f"activity-{mode}.svg").write_text(build_activity(stats, langs, updated_label, mode), encoding="utf-8")
        (ASSETS_DIR / f"portfolio-{mode}.svg").write_text(build_portfolio(mode), encoding="utf-8")
        print(f"Generated v2 {mode} SVGs.")


if __name__ == "__main__":
    main()

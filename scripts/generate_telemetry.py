#!/usr/bin/env python3
"""Generate telemetry-dark.svg and telemetry-light.svg (compact KPI + language strip).

Designed to pair cleanly with the animated contribution snake SVG (generated nightly
by .github/workflows/snake.yml) without duplicating the 53-week grid.
"""

from __future__ import annotations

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
            "User-Agent": "maddeladineshkumar-profile-telemetry",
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
            "User-Agent": "maddeladineshkumar-profile-telemetry",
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
                "User-Agent": "maddeladineshkumar-profile-telemetry",
            },
        )
        with urllib.request.urlopen(lreq, timeout=15) as lresp:
            langs = json.loads(lresp.read().decode("utf-8"))
        for k, v in langs.items():
            totals[k] = totals.get(k, 0) + int(v)
    return dict(sorted(totals.items(), key=lambda kv: -kv[1]))


def load_data() -> tuple[dict, dict[str, int]]:
    cal_path = DATA_DIR / "contrib_calendar.json"
    lang_path = DATA_DIR / "languages.json"

    cached_cal = json.loads(cal_path.read_text(encoding="utf-8"))
    cached_langs = json.loads(lang_path.read_text(encoding="utf-8"))

    pat = os.environ.get("GH_STATS_TOKEN", "").strip()
    if pat:
        live_cal = fetch_graphql(pat)
        live_total = live_cal["data"]["user"]["contributionsCollection"]["contributionCalendar"]["totalContributions"]
        if live_total >= 0:
            cal_path.write_text(json.dumps(live_cal, indent=2) + "\n", encoding="utf-8")
            cached_cal = live_cal
        try:
            live_langs = fetch_languages(pat)
            if live_langs:
                lang_path.write_text(json.dumps(live_langs, indent=2) + "\n", encoding="utf-8")
                cached_langs = live_langs
        except Exception as exc:
            print(f"Warning: language refresh skipped ({exc})")

    return cached_cal, cached_langs


def compute_stats(cal_json: dict) -> dict:
    cal = cal_json["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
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
    return {
        "total": int(cal["totalContributions"]),
        "active_days": active_days,
        "longest_streak": longest,
        "best_day_count": int(best_day["contributionCount"]),
        "best_day_date": best_day["date"],
        "start_date": days[0]["date"] if days else "",
        "end_date": days[-1]["date"] if days else "",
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
        "PLpgSQL": "#60A5FA",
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


def theme_colors(mode: str) -> dict:
    if mode == "dark":
        return {
            "bg_top": "#0A0812",
            "bg_bot": "#07060C",
            "surface": "#110E1C",
            "border": "#221D35",
            "border_soft": "#1A1629",
            "text_1": "#F5F3FA",
            "text_3": "#6D6682",
            "violet_soft": "#C084FC",
            "cyan": "#38BDF8",
            "emerald": "#34D399",
        }
    return {
        "bg_top": "#FFFFFF",
        "bg_bot": "#F7F5FC",
        "surface": "#F3F0FA",
        "border": "#DDD6F0",
        "border_soft": "#EAE4F5",
        "text_1": "#110E1C",
        "text_3": "#7B7391",
        "violet_soft": "#6D28D9",
        "cyan": "#0284C7",
        "emerald": "#059669",
    }


def render_svg(stats: dict, langs: dict[str, int], mode: str) -> str:
    c = theme_colors(mode)
    kpis = [
        ("CONTRIBUTIONS · 12M", f"{stats['total']:,}", c["text_1"]),
        ("ACTIVE DAYS", f"{stats['active_days']}", c["violet_soft"]),
        ("LONGEST STREAK", f"{stats['longest_streak']}d", c["cyan"]),
        ("PEAK DAY", f"{stats['best_day_count']}", c["emerald"]),
    ]
    kpi_svg = []
    for i, (lbl, val, vcol) in enumerate(kpis):
        x = 28 + i * 214
        sep = f'<line x1="{x - 16}" y1="24" x2="{x - 16}" y2="62" stroke="{c["border_soft"]}" stroke-width="1"/>' if i > 0 else ""
        kpi_svg.append(
            f'{sep}'
            f'<text x="{x}" y="34" class="mono" font-size="9.5" letter-spacing="1.0" fill="{c["text_3"]}">{lbl}</text>'
            f'<text x="{x}" y="62" class="sans" font-size="25" font-weight="700" letter-spacing="-0.6" fill="{vcol}">{val}</text>'
        )

    slices = lang_slices(langs)
    bar_x = 28
    bar_y = 88
    bar_w = 844
    bar_h = 8
    bar_segs = []
    legend_segs = []
    cursor = bar_x
    for i, (name, pct, col) in enumerate(slices):
        w_px = max(pct / 100.0 * bar_w, 4.0)
        if i == len(slices) - 1:
            w_px = max(bar_x + bar_w - cursor, 2.0)
        bar_segs.append(f'<rect x="{cursor:.2f}" y="{bar_y}" width="{w_px:.2f}" height="{bar_h}" fill="{col}"/>')
        cursor += w_px

        lx = 28 + i * 146
        legend_segs.append(
            f'<circle cx="{lx + 4}" cy="116" r="3.4" fill="{col}"/>'
            f'<text x="{lx + 14}" y="119.5" class="mono" font-size="10.4" fill="{c["text_1"]}">{name} '
            f'<tspan fill="{c["text_3"]}">{pct:.1f}%</tspan></text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 138" width="900" height="138" role="img" aria-label="Contribution metrics and language footprint">
  <title>Telemetry — {stats['total']} contributions ({stats['start_date']} to {stats['end_date']})</title>
  <defs>
    <linearGradient id="tbg-{mode}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{c['bg_top']}"/>
      <stop offset="100%" stop-color="{c['bg_bot']}"/>
    </linearGradient>
    <clipPath id="barClip-{mode}">
      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="4"/>
    </clipPath>
    <linearGradient id="barShimmer-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.32"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <style>
      .sans {{ font-family: {SANS}; }}
      .mono {{ font-family: {MONO}; }}
      .shimmer {{ animation: slideBar 5.5s ease-in-out infinite; }}
      @keyframes slideBar {{
        0% {{ transform: translateX(-260px); }}
        100% {{ transform: translateX(920px); }}
      }}
    </style>
  </defs>

  <rect x="0.75" y="0.75" width="898.5" height="136.5" rx="16" fill="url(#tbg-{mode})" stroke="{c['border']}" stroke-width="1.2"/>
  {''.join(kpi_svg)}
  <line x1="26" y1="74" x2="874" y2="74" stroke="{c['border_soft']}" stroke-width="1"/>
  <g clip-path="url(#barClip-{mode})">
    <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" fill="{c['surface']}"/>
    {''.join(bar_segs)}
    <rect x="{bar_x}" y="{bar_y}" width="180" height="{bar_h}" fill="url(#barShimmer-{mode})" class="shimmer"/>
  </g>
  {''.join(legend_segs)}
  <text x="872" y="119.5" class="mono" font-size="9.2" text-anchor="end" fill="{c['text_3']}">{stats['start_date']} → {stats['end_date']}</text>
</svg>
"""


def main():
    cal_json, langs = load_data()
    stats = compute_stats(cal_json)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for mode in ("dark", "light"):
        out = ASSETS_DIR / f"telemetry-{mode}.svg"
        svg = render_svg(stats, langs, mode)
        out.write_text(svg, encoding="utf-8")
        print(f"Wrote {out.name} ({len(svg)} bytes)")


if __name__ == "__main__":
    main()

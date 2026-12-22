#!/usr/bin/env python3
"""Generate telemetry-dark.svg and telemetry-light.svg from real GitHub contribution data.

In GitHub Actions, set GH_STATS_TOKEN (PAT with read:user + repo) to keep private
contributions and full language breakdown live. Without GH_STATS_TOKEN, the script
preserves the existing richer cached snapshot rather than overwriting with partial data.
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
            "User-Agent": "maddeladineshkumar-profile-telemetry",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_languages(token: str) -> dict[str, int]:
    req = urllib.request.Request(
        f"https://api.github.com/user/repos?per_page=100&affiliation=owner&type=all",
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
    weeks = cal["weeks"]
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

    current_streak = 0
    last_date = days[-1]["date"] if days else ""
    for d in reversed(days):
        if d["contributionCount"] > 0:
            current_streak += 1
        elif d["date"] == last_date:
            continue
        else:
            break

    best_day = max(days, key=lambda x: x["contributionCount"]) if days else {"date": "", "contributionCount": 0}
    return {
        "total": int(cal["totalContributions"]),
        "weeks": weeks,
        "days": days,
        "active_days": active_days,
        "longest_streak": longest,
        "current_streak": current_streak,
        "best_day_count": int(best_day["contributionCount"]),
        "best_day_date": best_day["date"],
        "start_date": days[0]["date"] if days else "",
        "end_date": last_date,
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
            "text_2": "#9E97B3",
            "text_3": "#6D6682",
            "violet": "#A855F7",
            "violet_soft": "#C084FC",
            "cyan": "#38BDF8",
            "emerald": "#34D399",
            # Obsidian -> Violet -> Cyan -> Emerald contribution ramp
            "ramp": ["#141122", "#3B2266", "#6D28D9", "#8B5CF6", "#34D399"],
            "cell_stroke": "#1C172D",
        }
    return {
        "bg_top": "#FFFFFF",
        "bg_bot": "#F7F5FC",
        "surface": "#F3F0FA",
        "border": "#DDD6F0",
        "border_soft": "#EAE4F5",
        "text_1": "#110E1C",
        "text_2": "#4D4663",
        "text_3": "#7B7391",
        "violet": "#7C3AED",
        "violet_soft": "#6D28D9",
        "cyan": "#0284C7",
        "emerald": "#059669",
        "ramp": ["#ECE8F6", "#D8C7FC", "#A78BFA", "#7C3AED", "#059669"],
        "cell_stroke": "#E3DDF1",
    }


def level_for_count(count: int, peak: int) -> int:
    if count <= 0:
        return 0
    if count <= 2:
        return 1
    if count <= 6:
        return 2
    if count <= 14:
        return 3
    return 4


def render_svg(stats: dict, langs: dict[str, int], mode: str) -> str:
    c = theme_colors(mode)
    weeks = stats["weeks"][-53:]
    peak = max((d["contributionCount"] for w in weeks for d in w["contributionDays"]), default=1)

    grid_x = 46
    grid_y = 104
    cell = 11.4
    gap = 3.8
    step = cell + gap

    # Month labels (prevent overlaps by requiring >= 3 columns spacing)
    month_labels = []
    last_month = None
    last_col = -5
    for w_idx, w in enumerate(weeks):
        if not w["contributionDays"]:
            continue
        first = dt.date.fromisoformat(w["contributionDays"][0]["date"])
        m_key = (first.year, first.month)
        if m_key != last_month and (w_idx - last_col) >= 3:
            last_month = m_key
            last_col = w_idx
            lx = grid_x + w_idx * step
            month_labels.append(
                f'<text x="{lx:.1f}" y="{grid_y - 9}" class="mono" font-size="9.2" fill="{c["text_3"]}">{first.strftime("%b")}</text>'
            )

    # Heatmap cells with subtle staggered shimmer wave across active squares
    cells = []
    for w_idx, w in enumerate(weeks):
        for day in w["contributionDays"]:
            d_obj = dt.date.fromisoformat(day["date"])
            # GitHub calendar uses Sunday=0 .. Saturday=6
            dow = (d_obj.weekday() + 1) % 7
            cnt = int(day["contributionCount"])
            lvl = level_for_count(cnt, peak)
            cx = grid_x + w_idx * step
            cy = grid_y + dow * step
            fill = c["ramp"][lvl]
            stroke_attr = f' stroke="{c["cell_stroke"]}" stroke-width="0.6"' if lvl == 0 else ""
            title = f"{day['date']}: {cnt} contribution{'s' if cnt != 1 else ''}"
            anim = ""
            if lvl >= 2:
                # Subtle organic shimmer synced by column index (sweeps left-to-right smoothly)
                delay = f"{(w_idx * 0.09 + dow * 0.05):.2f}s"
                lo = "0.70" if lvl < 4 else "0.78"
                anim = f'<animate attributeName="opacity" values="1;{lo};1" dur="5.2s" begin="{delay}" repeatCount="indefinite"/>'
            cells.append(
                f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="2.6" fill="{fill}"{stroke_attr}>'
                f'<title>{title}</title>{anim}</rect>'
            )

    # Weekday labels on left
    dow_labels = [
        (1, "M"),
        (3, "W"),
        (5, "F"),
    ]
    dow_svg = "\n  ".join(
        f'<text x="30" y="{grid_y + idx * step + 9.2:.1f}" class="mono" font-size="9" text-anchor="middle" fill="{c["text_3"]}">{lbl}</text>'
        for idx, lbl in dow_labels
    )

    # Legend on bottom right of heatmap
    legend_x = 762
    legend_y = 217
    legend_items = [f'<text x="{legend_x - 34}" y="{legend_y + 8.5}" class="mono" font-size="8.8" fill="{c["text_3"]}">Less</text>']
    for i, col in enumerate(c["ramp"]):
        legend_items.append(
            f'<rect x="{legend_x + i * 13}" y="{legend_y}" width="9.5" height="9.5" rx="2" fill="{col}"/>'
        )
    legend_items.append(f'<text x="{legend_x + 5 * 13 + 4}" y="{legend_y + 8.5}" class="mono" font-size="8.8" fill="{c["text_3"]}">More</text>')

    # Language stacked bar
    slices = lang_slices(langs)
    bar_x = 28
    bar_y = 246
    bar_w = 844
    bar_h = 7.5
    bar_segs = []
    legend_segs = []
    cursor = bar_x
    for i, (name, pct, col) in enumerate(slices):
        w_px = max(pct / 100.0 * bar_w, 4.0)
        if i == len(slices) - 1:
            w_px = max(bar_x + bar_w - cursor, 2.0)
        bar_segs.append(
            f'<rect x="{cursor:.2f}" y="{bar_y}" width="{w_px:.2f}" height="{bar_h}" fill="{col}"/>'
        )
        cursor += w_px

        lx = 28 + i * 150
        legend_segs.append(
            f'<circle cx="{lx + 4}" cy="272" r="3.4" fill="{col}"/>'
            f'<text x="{lx + 14}" y="275.5" class="mono" font-size="10.4" fill="{c["text_1"]}">{name} '
            f'<tspan fill="{c["text_3"]}">{pct:.1f}%</tspan></text>'
        )

    # Top stat strip (4 real verified metrics)
    kpis = [
        ("CONTRIBUTIONS · 12M", f"{stats['total']:,}", c["text_1"]),
        ("ACTIVE DAYS", f"{stats['active_days']}", c["violet_soft"]),
        ("LONGEST STREAK", f"{stats['longest_streak']}d", c["cyan"]),
        ("PEAK DAY", f"{stats['best_day_count']}", c["emerald"]),
    ]
    kpi_svg = []
    for i, (lbl, val, vcol) in enumerate(kpis):
        x = 28 + i * 214
        sep = f'<line x1="{x - 16}" y1="30" x2="{x - 16}" y2="66" stroke="{c["border_soft"]}" stroke-width="1"/>' if i > 0 else ""
        kpi_svg.append(
            f'{sep}'
            f'<text x="{x}" y="38" class="mono" font-size="9.5" letter-spacing="1.0" fill="{c["text_3"]}">{lbl}</text>'
            f'<text x="{x}" y="66" class="sans" font-size="25" font-weight="700" letter-spacing="-0.6" fill="{vcol}">{val}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 296" width="900" height="296" role="img" aria-label="Contribution telemetry and language footprint">
  <title>Contribution Telemetry — {stats['total']} contributions</title>
  <defs>
    <linearGradient id="tbg-{mode}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{c['bg_top']}"/>
      <stop offset="100%" stop-color="{c['bg_bot']}"/>
    </linearGradient>
    <clipPath id="barClip-{mode}">
      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="3.75"/>
    </clipPath>
    <linearGradient id="barShimmer-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.32"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <style>
      .sans {{ font-family: {SANS}; }}
      .mono {{ font-family: {MONO}; }}
      .shimmer {{
        animation: slideBar 5.5s ease-in-out infinite;
      }}
      @keyframes slideBar {{
        0% {{ transform: translateX(-260px); }}
        100% {{ transform: translateX(920px); }}
      }}
    </style>
  </defs>

  <rect x="0.75" y="0.75" width="898.5" height="294.5" rx="16" fill="url(#tbg-{mode})" stroke="{c['border']}" stroke-width="1.2"/>

  <!-- Top KPI Metrics Strip -->
  {''.join(kpi_svg)}
  <line x1="26" y1="80" x2="874" y2="80" stroke="{c['border_soft']}" stroke-width="1"/>

  <!-- Month & Weekday Labels -->
  {''.join(month_labels)}
  {dow_svg}

  <!-- 53-Week Heatmap Cells -->
  {''.join(cells)}

  <!-- Date span + Legend -->
  <text x="{grid_x}" y="226" class="mono" font-size="8.8" fill="{c['text_3']}">{stats['start_date']}  →  {stats['end_date']}  (public + private)</text>
  {''.join(legend_items)}

  <!-- Language Footprint Bar -->
  <line x1="26" y1="236" x2="874" y2="236" stroke="{c['border_soft']}" stroke-width="1"/>
  <g clip-path="url(#barClip-{mode})">
    <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" fill="{c['surface']}"/>
    {''.join(bar_segs)}
    <rect x="{bar_x}" y="{bar_y}" width="180" height="{bar_h}" fill="url(#barShimmer-{mode})" class="shimmer"/>
  </g>
  {''.join(legend_segs)}
  <text x="872" y="275.5" class="mono" font-size="9.2" text-anchor="end" fill="{c['text_3']}">BY SOURCE BYTES</text>
</svg>
"""


def main():
    cal_json, langs = load_data()
    stats = compute_stats(cal_json)
    print(
        f"Stats: total={stats['total']}, active_days={stats['active_days']}, "
        f"longest={stats['longest_streak']}, current={stats['current_streak']}, "
        f"peak={stats['best_day_count']} ({stats['best_day_date']})"
    )
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for mode in ("dark", "light"):
        out = ASSETS_DIR / f"telemetry-{mode}.svg"
        svg = render_svg(stats, langs, mode)
        out.write_text(svg, encoding="utf-8")
        print(f"Wrote {out.name} ({len(svg)} bytes)")


if __name__ == "__main__":
    main()

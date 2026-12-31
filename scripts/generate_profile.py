#!/usr/bin/env python3
"""Generate the profile SVGs from the saved artwork and activity data.

When GH_STATS_TOKEN is provided (e.g. in GitHub Actions), refreshes real public +
private contribution data and language byte ratios live from GitHub API.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import base64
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
        data = json.loads(resp.read().decode("utf-8"))
    if data.get("errors") or not data.get("data", {}).get("user"):
        raise RuntimeError(
            f"GitHub GraphQL error (check GH_STATS_TOKEN validity/expiration): {data.get('errors', data)}"
        )
    return data


def fetch_languages(token: str) -> dict[str, int]:
    repos: list[dict] = []
    page = 1
    while True:
        req = urllib.request.Request(
            f"https://api.github.com/user/repos?per_page=100&page={page}&affiliation=owner",
            headers={
                "Authorization": f"bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "maddeladineshkumar-profile-v3",
            },
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            batch = json.loads(resp.read().decode("utf-8"))
        if not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1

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
    return dict(sorted(totals.items(), key=lambda kv: (-kv[1], kv[0])))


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
            updated_label = (
                dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30)))
                .strftime("%b %d · %I:%M %p IST")
            )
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


ART = ROOT / "art"


def palette(mode):
    if mode == "dark":
        return "#0c1126", "#f6f7ff", "#b3c0dd", "#75f2d1", "#ad9cff", "#769aff"
    return "#eef2ff", "#121837", "#445279", "#007660", "#694bc6", "#345fdd"


def text(x, y, value, size, color, weight=400, mono=False, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="{MONO if mono else SANS}" '
            f'font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" '
            f'fill="{color}">{html.escape(str(value))}</text>')


def panel(title, height, bg, body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 920 {height}" width="920" height="{height}" role="img">
<title>{html.escape(title)}</title>
<clipPath id="panel"><rect width="920" height="{height}" rx="18"/></clipPath>
<g clip-path="url(#panel)">
<rect width="920" height="{height}" fill="{bg}"/>
{body}
</g>
</svg>
"""


def star(x, y, radius, color):
    return f'<path transform="translate({x} {y}) scale({radius/10})" fill="{color}" d="M0-10Q1-1 10 0Q1 1 0 10Q-1 1-10 0Q-1-1 0-10"/>'


def build_hero(mode):
    bg, ink, muted, mint, lilac, blue = palette(mode)
    knot = base64.b64encode((ART / "knot.webp").read_bytes()).decode()
    name = (ART / "name.svgfrag").read_text()
    body = f"""
<radialGradient id="sky">
  <stop stop-color="#526cff" stop-opacity=".46"/>
  <stop offset="1" stop-color="#5555d9" stop-opacity="0"/>
</radialGradient>
<ellipse cx="685" cy="162" rx="375" ry="300" fill="url(#sky)"/>
<g transform="rotate(-23 690 170)" fill="none" stroke="{muted}" stroke-opacity=".37">
  <ellipse cx="690" cy="170" rx="289" ry="86"/>
  <ellipse cx="690" cy="170" rx="247" ry="156" stroke-dasharray="2 6"/>
  <circle cx="460" cy="118" r="4" fill="{mint}" stroke="none"/>
  <circle cx="907" cy="227" r="5" fill="{lilac}" stroke="none"/>
</g>
{star(508,65,10,lilac)}{star(867,258,13,mint)}{star(465,251,5,ink)}
<style>
@media (prefers-reduced-motion: no-preference) {{
  .knot {{ animation: drift 9s ease-in-out infinite; transform-origin: 685px 173px; }}
  @keyframes drift {{ 50% {{ transform: translateY(-4px) rotate(3deg); }} }}
}}
</style>
<image class="knot" x="490" y="21" width="390" height="304" xlink:href="data:image/webp;base64,{knot}"/>
<g fill="{mint}" transform="translate(53 46)">
  {''.join(f'<rect x="-1.9" y="-15" width="3.8" height="30" transform="rotate({i*30})"/>' for i in range(6))}
</g>
<g letter-spacing="1.6">{text(82,52,"AI & DATA SCIENCE",16,mint,700,True)}</g>
<g fill="{ink}">{name}</g>
<circle cx="301" cy="215" r="8" fill="{mint}"/>
{text(42,274,"B.Tech · Amrita Vishwa Vidyapeetham",19,ink,500)}
{text(42,305,"Coimbatore, India   /   2025–2029",15,muted,400,True)}
"""
    return panel("M. Dinesh Kumar — AI & Data Science", 346, bg, body)


def lang_slices(langs, mode):
    _, _, muted, mint, lilac, blue = palette(mode)
    colors = [mint, lilac, blue, "#ffab91" if mode == "dark" else "#bd4838"]
    total = sum(langs.values()) or 1
    major = []
    other_bytes = 0
    for name, b in sorted(langs.items(), key=lambda kv: (-kv[1], kv[0])):
        pct = b * 100.0 / total
        if pct >= 1.5 and len(major) < 4:
            major.append((name, pct, colors[len(major)]))
        else:
            other_bytes += b
    if other_bytes > 0:
        major.append(("Other", other_bytes * 100.0 / total, muted))
    return major


def build_activity(stats, langs, updated_label, mode):
    bg, ink, muted, mint, lilac, blue = palette(mode)
    metrics = [
        (40, stats["total"], "Contributions"),
        (264, stats["active_days"], "Active days"),
        (480, str(stats["longest_streak"]) + "d", "Best streak"),
        (694, stats["best_day_count"], "Peak day"),
    ]
    body = f"""
<linearGradient id="bars" x2="0" y2="1">
  <stop stop-color="{mint}"/><stop offset=".55" stop-color="{blue}"/>
  <stop offset="1" stop-color="{lilac}"/>
</linearGradient>
{text(40,34,"Weekly activity",18,ink,600)}
{text(880,33,"Last 12 months  ·  " + updated_label,13,muted,400,True,"end")}
"""
    for x, val, label in metrics:
        body += text(x, 82, val, 36, mint if x == 40 else ink, 700)
        body += text(x, 106, label, 16, muted)
    weekly = stats["weekly"]
    peak = max(weekly + [1])
    step = 840 / max(1, len(weekly))
    previous = None
    for i, (count, date) in enumerate(zip(weekly, stats["week_dates"])):
        x = 40 + i * step
        height = 4 + 75 * count / peak
        fill = "url(#bars)" if count else muted
        body += (f'<rect x="{x:.1f}" y="{196-height:.1f}" width="{step-4:.1f}" '
                 f'height="{height:.1f}" rx="2" fill="{fill}" opacity="{1 if count else .32}"/>')
        # Label each month at its first weekly bar.
        if date and date[:7] != previous and (i > 0 or date[-2:] <= "07") and x < 855:
            body += text(round(x), 216, dt.date.fromisoformat(date).strftime("%b"), 13, muted, mono=True)
            previous = date[:7]
    slices = lang_slices(langs, mode)
    start = 40
    widths = [len(name) * 8 + 82 for name, _, _ in slices]
    gap = (840 - sum(widths)) / max(1, len(widths)-1)
    cursor = 40
    for (name, pct, color), width in zip(slices, widths):
        length = pct * 8.4
        body += f'<rect x="{start:.2f}" y="238" width="{max(.1,length-2):.2f}" height="6" rx="2" fill="{color}"/>'
        start += length
        body += f'<circle cx="{cursor+5}" cy="268" r="5" fill="{color}"/>'
        body += text(cursor+18, 273, f"{name} {pct:.1f}%", 14, ink, 500)
        cursor += width + gap
    return panel("Contributions by week and languages by source bytes", 296, bg, body)


def build_portfolio(mode):
    bg, ink = ("#83f2d6", "#0c1126") if mode == "dark" else ("#172144", "#ffffff")
    rings = "".join(f'<ellipse cx="{330+i*9}" cy="38" rx="18" ry="66" transform="rotate({i*4-52} {330+i*9} 38)"/>' for i in range(33))
    body = f"""
{text(40,47,"mdinesh.online",25,ink,700)}
<g fill="none" stroke="{ink}" opacity=".45">{rings}</g>
{text(836,45,"View portfolio",18,ink,600,False,"end")}
<path d="M855 48L875 28M856 28H875V47" stroke="{ink}" stroke-width="3" fill="none"/>
"""
    return panel("View portfolio at mdinesh.online", 76, bg, body)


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
        print(f"Generated {mode} SVGs.")


if __name__ == "__main__":
    main()

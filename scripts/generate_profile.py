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
        return "#151515", "#fffaf1", "#beb9b3", "#ff5035", "#e8c39c", "#a7bbee"
    return "#f6f2ea", "#161514", "#57524c", "#cc2d14", "#965600", "#435792"


def text(x, y, value, size, color, weight=400, mono=False, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="{MONO if mono else SANS}" '
            f'font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" '
            f'fill="{color}">{html.escape(str(value))}</text>')


def panel(title, height, bg, body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 920 {height}" width="920" height="{height}" role="img">
<title>{html.escape(title)}</title>
<clipPath id="panel"><rect width="920" height="{height}" rx="9"/></clipPath>
<g clip-path="url(#panel)">
<rect width="920" height="{height}" fill="{bg}"/>
{body}
</g>
</svg>
"""


def build_hero(mode, static=False):
    bg, ink, muted, red, _, _ = palette(mode)
    knot = base64.b64encode((ART / "knot.webp").read_bytes()).decode()
    still = base64.b64encode((ART / "still.webp").read_bytes()).decode()
    if static:
        knot = still
    name = (ART / "name.svgfrag").read_text()
    body = f"""
<style>
.still {{ display:none }}
@media (prefers-reduced-motion: reduce) {{
  .spin {{ display:none }}
  .still {{ display:inline }}
}}
</style>
<circle cx="699" cy="171" r="135" fill="#ff4025"/>
<image class="spin" x="522" y="1" width="346" height="346" xlink:href="data:image/webp;base64,{knot}"/>
<image class="still" x="522" y="1" width="346" height="346" xlink:href="data:image/webp;base64,{still}"/>
<g fill="{red}" transform="translate(46 30) skewX(-22)">
<path d="M0 0h6v17H0zM10 0h6v17h-6zM20 0h6v17h-6z"/></g>
<g letter-spacing="1.8">{text(84,45,"AI & DATA SCIENCE",15,ink,600,True)}</g>
<g fill="{ink}">{name}</g>
<path stroke="{red}" stroke-width="4" d="M42 208h46"/>
{text(42,285,"B.Tech · Amrita Vishwa Vidyapeetham",19,ink,500)}
{text(42,314,"Coimbatore, India   /   2025–2029",15,muted,400,True)}
"""
    return panel("M. Dinesh Kumar — AI & Data Science", 348, bg, body)


def lang_slices(langs, mode):
    _, _, muted, red, sand, blue = palette(mode)
    colors = [red, sand, blue, "#c09cce" if mode == "dark" else "#814d90"]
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


def build_activity(stats, langs, updated_label, mode, static=False):
    bg, ink, muted, red, sand, blue = palette(mode)
    metrics = [
        (40, stats["total"], "Contributions"),
        (264, stats["active_days"], "Active days"),
        (480, str(stats["longest_streak"]) + "d", "Best streak"),
        (694, stats["best_day_count"], "Peak day"),
    ]
    body = f"""
<style>
@media (prefers-reduced-motion: no-preference) {{
  .trace {{ animation: reveal 1.8s ease-out both }}
  .pulse {{ animation: scan 8s linear infinite }}
  .beacon {{ transform-box:fill-box; transform-origin:center; animation: breathe 2.6s ease-out infinite }}
  @keyframes reveal {{ from {{ stroke-dashoffset: 1000 }} to {{ stroke-dashoffset:0 }} }}
  @keyframes scan {{ from {{ stroke-dashoffset:95 }} to {{ stroke-dashoffset:-1055 }} }}
  @keyframes breathe {{ from {{ transform:scale(.6);opacity:.85 }} to {{ transform:scale(2.8);opacity:0 }} }}
}}
@media (prefers-reduced-motion: reduce) {{ .pulse {{ display:none }} }}
</style>
<linearGradient id="area" x2="0" y2="1">
  <stop stop-color="{red}" stop-opacity=".48"/>
  <stop offset="1" stop-color="{red}" stop-opacity=".02"/>
</linearGradient>
{text(40,34,"WEEKLY ACTIVITY",15,ink,600,True)}
{text(880,33,"Last 12 months  ·  " + updated_label,13,muted,400,True,"end")}
"""
    for x, val, label in metrics:
        body += text(x, 85, val, 39, ink, 600)
        body += text(x, 109, label, 16, muted)
        if x > 40:
            body += f'<path d="M{x-30} 58v50" stroke="{muted}" opacity=".3"/>'
    weekly = stats["weekly"]
    peak = max(weekly + [1])
    step = 840 / max(1, len(weekly)-1)
    previous = None
    path = ""
    for y in (128, 164, 200):
        body += f'<path d="M40 {y}H880" stroke="{muted}" opacity=".28" stroke-dasharray="2 5"/>'
    for i, (count, date) in enumerate(zip(weekly, stats["week_dates"])):
        x = 40 + i * step
        y = 200 - 72 * count / peak
        mid = x - step / 2
        if i:
            path += f" C{mid:.1f} {last_y:.1f} {mid:.1f} {y:.1f} {x:.1f} {y:.1f}"
        else:
            path = f"M{x} {y:.1f}"
        last_y = y
        if date and date[:7] != previous and (i > 0 or date[-2:] <= "07") and x < 862:
            body += text(round(x), 222, dt.date.fromisoformat(date).strftime("%b"), 13, muted, mono=True)
            previous = date[:7]
    if path:
        body += f"""
<path d="{path} V201H40Z" fill="url(#area)"/>
<g fill="none" stroke-linecap="round">
  <path d="{path}" stroke="{red}" stroke-width="2.8" class="trace" pathLength="1000" stroke-dasharray="1000"/>
  <path d="{path}" stroke="{ink}" stroke-width="3" class="pulse" pathLength="1000" stroke-dasharray="45 1105"/>
  <path d="{path}" stroke="{red}" stroke-width="7" class="pulse" style="animation-delay:-.306s" pathLength="1000" stroke-dasharray="1 1149"/>
</g>
<circle class="beacon" cx="{x}" cy="{y}" r="5" fill="{red}"/>
<circle cx="{x}" cy="{y}" r="4.5" fill="{red}" stroke="{bg}" stroke-width="1.5"/>
"""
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
    if static:
        body += "<style>* { animation:none !important } .pulse, .beacon { display:none }</style>"
    return panel("Contributions by week and languages by source bytes", 296, bg, body)


def build_portfolio(mode):
    bg, ink, muted, red, _, _ = palette(mode)
    body = f"""
<path d="M0 0H920V76H0Z" fill="#ff5035"/>
{text(40,48,"mdinesh.online",27,"#111111",700)}
<g fill="#111111" transform="translate(600 0) skewX(-22)">
{''.join(f'<rect x="{-i*15}" width="{12-i*.55}" height="76"/>' for i in range(21))}
</g>
{text(836,45,"View portfolio",18,"#111111",600,False,"end")}
<path d="M855 48L875 28M856 28H875V47" stroke="#111111" stroke-width="3" fill="none"/>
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
        (ASSETS_DIR / f"hero-static-{mode}.svg").write_text(build_hero(mode, static=True), encoding="utf-8")
        (ASSETS_DIR / f"activity-static-{mode}.svg").write_text(
            build_activity(stats, langs, updated_label, mode, static=True), encoding="utf-8"
        )
        print(f"Generated {mode} SVGs.")


if __name__ == "__main__":
    main()

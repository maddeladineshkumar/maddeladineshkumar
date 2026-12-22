# Profile Maintenance Guide

This file is not displayed on your GitHub profile page — only `README.md` is rendered there.

## 1. Remove the Portfolio Card Later
In `README.md`, delete everything between `<!-- PORTFOLIO:START -->` and `<!-- PORTFOLIO:END -->` (inclusive), plus the `Portfolio · ` link at the bottom if you wish.

## 2. Add Future Public Projects
Place project showcase cards between `<!-- PROJECTS:START -->` and `<!-- PROJECTS:END -->` in `README.md`.

## 3. Keep Private Contributions & Language Stats Auto-Updating
By default, GitHub Actions' built-in `GITHUB_TOKEN` only sees **public** contributions.
- `scripts/generate_telemetry.py` preserves the cached `data/contrib_calendar.json` and `data/languages.json` snapshot when `GH_STATS_TOKEN` is not set so your heatmap never downgrades to partial data.
- To enable automatic daily updates including private contributions:
  1. Create a fine-grained or classic Personal Access Token with `read:user` and `repo` (read) scope.
  2. Add it as a repository secret named `GH_STATS_TOKEN` under **Settings → Secrets and variables → Actions**.
  3. Re-run **Update Profile Telemetry** and **Generate Contribution Snake** from the **Actions** tab.

## 4. Regenerate Assets Locally
```bash
python3 scripts/generate_assets.py
python3 scripts/generate_telemetry.py
```

## 5. Roll Back / Revert
- Individual changes: `git log --oneline` and `git revert <commit>`.
- Full revert (profile metadata + optional repo hide/delete): run the local backup script at `/home/dinesh/.gemini/antigravity/scratch/github-profile-backup/revert.sh`.

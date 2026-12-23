# Profile Setup & Live Sync Guide

This file is not shown on your GitHub profile page — only `README.md` is rendered there.

## 1. Enable Live Auto-Updates (Including Private Contributions)
GitHub Actions' built-in `GITHUB_TOKEN` cannot read private repositories, so without a secret this workflow preserves the last full snapshot instead of overwriting it with partial public-only counts.

To turn on **automatic live syncing**:
1. Create a **classic Personal Access Token** (or fine-grained token) with `read:user` and `repo` (read) scopes.
2. Add it as a repository secret named **`GH_STATS_TOKEN`** under:
   **Settings → Secrets and variables → Actions → New repository secret**.
3. The workflow runs **hourly** automatically (`cron: "17 * * * *"` — off the top of the hour to avoid GitHub queue congestion), displays timestamps in **IST**, and only commits when your contributions or languages actually change. You can also click **Run workflow** manually anytime.

### Optional: Instant Update on Every Push to Any Repo
GitHub only fires `push` events inside the repo you pushed to. If you want an **instant** refresh right after pushing to another repo, drop this 10-line workflow into that repo (with the same `GH_STATS_TOKEN` secret):

```yaml
name: Notify Profile Activity
on:
  push:
jobs:
  ping:
    runs-on: ubuntu-latest
    steps:
      - run: |
          curl -fsSL -X POST \
            -H "Accept: application/vnd.github+json" \
            -H "Authorization: Bearer ${{ secrets.GH_STATS_TOKEN }}" \
            https://api.github.com/repos/maddeladineshkumar/maddeladineshkumar/dispatches \
            -d '{"event_type":"contribution-pushed"}'
```

## 2. Remove the Portfolio Strip Later
Delete everything between `<!-- PORTFOLIO:START -->` and `<!-- PORTFOLIO:END -->` in `README.md`.

## 3. Add Future Public Projects
Place project cards between `<!-- PROJECTS:START -->` and `<!-- PROJECTS:END -->` in `README.md`.

## 4. Revert Everything
- Undo a commit: `git log --oneline` then `git revert <commit>`.
- Restore original profile metadata (and optionally hide/delete the repo):
  `/home/dinesh/.gemini/antigravity/scratch/github-profile-backup/revert.sh`

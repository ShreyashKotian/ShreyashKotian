# Profile Repository Maintenance Guide

This guide explains how to keep **`ShreyashKotian/ShreyashKotian`** accurate, fast, and secure over time.

---

## Repository Layout

```text
ShreyashKotian/
├── README.md                              # GitHub Profile README
├── .github/workflows/
│   ├── contribution-snake.yml             # Generates dark/light snake SVGs to `output` branch
│   └── update-stats.yml                   # Regenerates theme-aware SVG stats daily
├── scripts/
│   └── generate_stats.py                  # Stdlib Python GraphQL -> SVG generator
├── assets/
│   ├── banners/                           # header.svg, footer.svg
│   ├── branding/                          # section-divider.svg
│   ├── diagrams/                          # 5 workflow & architecture SVGs
│   ├── projects/                          # Optimized WebP live screenshots
│   └── stats/                             # Auto-generated dark/light stats SVGs
└── docs/
    ├── MAINTENANCE.md
    ├── PROFILE_SETUP.md
    └── SOURCE_VERIFICATION.md
```

---

## Automated Workflows

### 1. GitHub Stats Cards (`.github/workflows/update-stats.yml`)
- **Schedule:** Runs daily at `03:00 UTC` and on `workflow_dispatch`.
- **Auth:** Uses the built-in `${{ secrets.GITHUB_TOKEN }}` (`permissions: contents: write`) — no PAT or external Vercel service required.
- **Outputs:** Updates `assets/stats/{github-stats,top-langs,activity}-{dark,light}.svg` only when metrics change.
- **Local run:** Ensure GitHub CLI (`gh`) is authenticated, then run:
  ```bash
  python scripts/generate_stats.py
  ```

### 2. Contribution Snake (`.github/workflows/contribution-snake.yml`)
- **Schedule:** Runs daily at `04:00 UTC` and on `workflow_dispatch`.
- **Action:** Uses `Platane/snk/svg-only@v3` and publishes `github-contribution-grid-snake.svg` and `github-contribution-grid-snake-dark.svg` to the orphan `output` branch via `${{ secrets.GITHUB_TOKEN }}`.
- **First-Time Activation:** Immediately after pushing `main`, run the workflow once manually so the `output` branch is created before visitors load the README:
  ```bash
  gh workflow run contribution-snake.yml -R ShreyashKotian/ShreyashKotian
  ```

---

## Refreshing Project Screenshots

1. Capture clean desktop (`1440×900` or `1280×800`) visitor-mode screenshots with no test accounts signed in, no private admin URLs, and no customer PII.
2. Convert to optimized WebP (`width <= 1200px`, target `< 100 KB`) using Pillow or `cwebp`.
3. Overwrite the target image in `assets/projects/<project>/` and verify in `README.md`.

---

## Security Hygiene Checklist

Before committing any updates:
- Confirm **zero** API keys, `.env` values, personal phone numbers, dates of birth, or original resume PDFs exist in the repo.
- Confirm any admin or CRM screenshot uses synthetic/sanitized demo data only (e.g., `@example.com` addresses).
- Keep all embedded links pointing only to verified live sites and public repositories.

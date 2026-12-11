"""Generate authentic, theme-aware GitHub statistics SVGs for ShreyashKotian."""
from __future__ import annotations

import json
import os
import subprocess
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

USERNAME = os.environ.get("GH_USERNAME", "ShreyashKotian")
OUT_DIR = Path(__file__).resolve().parent.parent / "assets" / "stats"

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    login
    name
    createdAt
    followers { totalCount }
    following { totalCount }
    repositories(first: 100, privacy: PUBLIC, isFork: false, ownerAffiliations: OWNER) {
      totalCount
      nodes {
        name
        stargazerCount
        forkCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node { name color }
          }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      totalRepositoryContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
  }
}
"""

THEMES = {
    "dark": {
        "bg": "#0D1117",
        "card": "#161B22",
        "border": "#30363D",
        "text": "#F0F6FC",
        "muted": "#8B949E",
        "cyan": "#22D3EE",
        "indigo": "#6366F1",
        "emerald": "#1DCD9F",
        "track": "#21262D",
        "heat": ["#161B22", "#0E4429", "#006D32", "#26A641", "#39D353"],
    },
    "light": {
        "bg": "#FFFFFF",
        "card": "#F6F8FA",
        "border": "#D0D7DE",
        "text": "#1F2328",
        "muted": "#57606A",
        "cyan": "#0891B2",
        "indigo": "#4F46E5",
        "emerald": "#059669",
        "track": "#EAECEF",
        "heat": ["#EBEDF0", "#9BE9A8", "#40C463", "#30A14E", "#216E39"],
    },
}


def fetch_github_stats(login: str) -> dict:
    """Fetch public GitHub profile and contribution metrics via GraphQL."""
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": login}}).encode("utf-8")
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=payload,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "User-Agent": f"{login}-profile-stats",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    else:
        proc = subprocess.run(
            ["gh", "api", "graphql", "-f", f"query={GRAPHQL_QUERY}", "-F", f"login={login}"],
            capture_output=True,
            text=True,
            check=True,
        )
        data = json.loads(proc.stdout)

    if "errors" in data:
        raise RuntimeError(f"GitHub GraphQL error: {data['errors']}")
    return data["data"]["user"]


def compute_metrics(user: dict) -> dict:
    """Aggregate public repository, language, and calendar metrics."""
    repos = user["repositories"]["nodes"]
    cc = user["contributionsCollection"]
    cal = cc["contributionCalendar"]

    total_stars = sum(r["stargazerCount"] for r in repos)
    total_forks = sum(r["forkCount"] for r in repos)

    lang_totals: dict[str, dict] = {}
    for repo in repos:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            color = edge["node"]["color"] or "#8B949E"
            size = edge["size"]
            if name not in lang_totals:
                lang_totals[name] = {"size": 0, "color": color}
            lang_totals[name]["size"] += size

    total_bytes = sum(v["size"] for v in lang_totals.values()) or 1
    top_langs = sorted(
        [
            {"name": k, "color": v["color"], "size": v["size"], "pct": v["size"] * 100.0 / total_bytes}
            for k, v in lang_totals.items()
        ],
        key=lambda item: -item["size"],
    )

    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    active_days = sum(1 for d in days if d["contributionCount"] > 0)

    # Compute current and longest streaks within the 52-week calendar window
    longest_streak = 0
    running = 0
    for d in days:
        if d["contributionCount"] > 0:
            running += 1
            longest_streak = max(longest_streak, running)
        else:
            running = 0

    return {
        "login": user["login"],
        "member_year": user["createdAt"][:4],
        "public_repos": user["repositories"]["totalCount"],
        "followers": user["followers"]["totalCount"],
        "total_stars": total_stars,
        "total_forks": total_forks,
        "commits_year": cc["totalCommitContributions"],
        "prs_year": cc["totalPullRequestContributions"],
        "issues_year": cc["totalIssueContributions"],
        "repos_created_year": cc["totalRepositoryContributions"],
        "contributions_year": cal["totalContributions"],
        "active_days_year": active_days,
        "longest_streak_year": longest_streak,
        "top_langs": top_langs,
        "weeks": cal["weeks"],
        "updated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d UTC"),
    }


def render_stats_card(metrics: dict, theme_name: str) -> str:
    """Render the GitHub overview statistics SVG card."""
    t = THEMES[theme_name]
    rows = [
        ("Public Repositories", str(metrics["public_repos"]), t["cyan"]),
        ("Total Stars Earned", str(metrics["total_stars"]), t["indigo"]),
        ("Contributions (12 Mo)", str(metrics["contributions_year"]), t["emerald"]),
        ("Commits (12 Mo)", str(metrics["commits_year"]), t["cyan"]),
        ("Pull Requests (12 Mo)", str(metrics["prs_year"]), t["indigo"]),
        ("Followers / Since", f"{metrics['followers']}  •  {metrics['member_year']}", t["emerald"]),
    ]
    rows_svg = []
    for idx, (label, val, dot) in enumerate(rows):
        y = 74 + idx * 24
        rows_svg.append(
            f'  <circle cx="28" cy="{y - 4}" r="3.5" fill="{dot}" />'
            f'  <text x="42" y="{y}" font-size="12.5" fill="{t["muted"]}" class="sans">{escape(label)}</text>'
            f'  <text x="315" y="{y}" text-anchor="end" font-size="13" fill="{t["text"]}" class="mono-b">{escape(val)}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 495 224" width="495" height="224" role="img" aria-label="GitHub Statistics for {escape(metrics['login'])}">
  <defs>
    <linearGradient id="stRing-{theme_name}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['cyan']}" />
      <stop offset="55%" stop-color="{t['indigo']}" />
      <stop offset="100%" stop-color="{t['emerald']}" />
    </linearGradient>
  </defs>
  <style>
    .title {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif; font-weight: 700; }}
    .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif; font-weight: 500; }}
    .mono {{ font-family: 'SFMono-Regular', Consolas, Menlo, monospace; font-weight: 500; }}
    .mono-b {{ font-family: 'SFMono-Regular', Consolas, Menlo, monospace; font-weight: 700; }}
  </style>
  <rect x="0.75" y="0.75" width="493.5" height="222.5" rx="12" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.5" />
  <rect x="24" y="16" width="84" height="3" rx="1.5" fill="url(#stRing-{theme_name})" />
  <text x="24" y="38" font-size="15.5" fill="{t['text']}" class="title">{escape(metrics['login'])}&apos;s GitHub Overview</text>
  <text x="471" y="37" text-anchor="end" font-size="10" fill="{t['muted']}" class="mono">PUBLIC GRAPH</text>
  <line x1="24" y1="50" x2="471" y2="50" stroke="{t['border']}" stroke-width="1" />
{chr(10).join(rows_svg)}
  <g transform="translate(408, 128)">
    <circle cx="0" cy="0" r="46" fill="{t['card']}" stroke="{t['track']}" stroke-width="7" />
    <circle cx="0" cy="0" r="46" fill="none" stroke="url(#stRing-{theme_name})" stroke-width="7" stroke-dasharray="225 289" stroke-linecap="round" transform="rotate(-90)" />
    <text x="0" y="-2" text-anchor="middle" font-size="22" fill="{t['text']}" class="mono-b">{metrics['contributions_year']}</text>
    <text x="0" y="15" text-anchor="middle" font-size="9.5" fill="{t['muted']}" class="mono">12M CONTS</text>
  </g>
  <text x="471" y="210" text-anchor="end" font-size="9.5" fill="{t['muted']}" class="mono">Updated {escape(metrics['updated_utc'])}</text>
</svg>
"""


def render_langs_card(metrics: dict, theme_name: str) -> str:
    """Render the public non-fork language breakdown SVG card."""
    t = THEMES[theme_name]
    langs = metrics["top_langs"][:6]
    other_pct = sum(l["pct"] for l in metrics["top_langs"][6:])
    if other_pct >= 0.1:
        langs = langs + [{"name": "Other", "color": t["muted"], "pct": other_pct}]

    bar_x, bar_y, bar_w, bar_h = 24, 66, 447, 10
    segs = []
    cur_x = float(bar_x)
    for item in langs:
        seg_w = max(2.0, bar_w * (item["pct"] / 100.0))
        if cur_x + seg_w > bar_x + bar_w:
            seg_w = (bar_x + bar_w) - cur_x
        segs.append(
            f'    <rect x="{cur_x:.2f}" y="{bar_y}" width="{seg_w:.2f}" height="{bar_h}" fill="{item["color"]}" />'
        )
        cur_x += seg_w

    items_svg = []
    for idx, item in enumerate(langs[:8]):
        col = idx % 2
        row = idx // 2
        ix = 26 + col * 228
        iy = 104 + row * 26
        items_svg.append(
            f'  <circle cx="{ix}" cy="{iy - 4}" r="4.5" fill="{item["color"]}" />'
            f'  <text x="{ix + 12}" y="{iy}" font-size="12.5" fill="{t["text"]}" class="sans">{escape(item["name"])}</text>'
            f'  <text x="{ix + 206}" y="{iy}" text-anchor="end" font-size="12" fill="{t["muted"]}" class="mono">{item["pct"]:.1f}%</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 495 224" width="495" height="224" role="img" aria-label="Top Languages for {escape(metrics['login'])}">
  <defs>
    <clipPath id="langBarClip-{theme_name}">
      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="5" />
    </clipPath>
    <linearGradient id="langAccent-{theme_name}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['cyan']}" />
      <stop offset="100%" stop-color="{t['indigo']}" />
    </linearGradient>
  </defs>
  <style>
    .title {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif; font-weight: 700; }}
    .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif; font-weight: 500; }}
    .mono {{ font-family: 'SFMono-Regular', Consolas, Menlo, monospace; font-weight: 500; }}
  </style>
  <rect x="0.75" y="0.75" width="493.5" height="222.5" rx="12" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.5" />
  <rect x="24" y="16" width="84" height="3" rx="1.5" fill="url(#langAccent-{theme_name})" />
  <text x="24" y="38" font-size="15.5" fill="{t['text']}" class="title">Most Used Languages (Public Repos)</text>
  <text x="471" y="37" text-anchor="end" font-size="10" fill="{t['muted']}" class="mono">NON-FORK</text>
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="5" fill="{t['track']}" />
  <g clip-path="url(#langBarClip-{theme_name})">
{chr(10).join(segs)}
  </g>
{chr(10).join(items_svg)}
  <text x="471" y="210" text-anchor="end" font-size="9.5" fill="{t['muted']}" class="mono">By repository byte share • {escape(metrics['updated_utc'])}</text>
</svg>
"""


def render_activity_card(metrics: dict, theme_name: str) -> str:
    """Render a 52-week contribution heatmap + summary SVG card."""
    t = THEMES[theme_name]
    weeks = metrics["weeks"][-52:]
    cell = 13.5
    gap = 4.2
    start_x = 34
    start_y = 74

    cells = []
    for w_idx, week in enumerate(weeks):
        for d_idx, day in enumerate(week["contributionDays"]):
            cnt = day["contributionCount"]
            if cnt == 0:
                level = 0
            elif cnt <= 3:
                level = 1
            elif cnt <= 9:
                level = 2
            elif cnt <= 20:
                level = 3
            else:
                level = 4
            cx = start_x + w_idx * (cell + gap)
            cy = start_y + d_idx * (cell + gap)
            cells.append(
                f'  <rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="3" fill="{t["heat"][level]}" stroke="{t["border"]}" stroke-opacity="0.35" stroke-width="0.6" />'
            )

    legend_x = 805
    legend_cells = []
    for i, col in enumerate(t["heat"]):
        legend_cells.append(
            f'  <rect x="{legend_x + i * 16}" y="206" width="12" height="12" rx="2.5" fill="{col}" stroke="{t["border"]}" stroke-opacity="0.4" stroke-width="0.6" />'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 990 236" width="100%" role="img" aria-label="52-Week Contribution Activity for {escape(metrics['login'])}">
  <defs>
    <linearGradient id="actAccent-{theme_name}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['cyan']}" />
      <stop offset="50%" stop-color="{t['indigo']}" />
      <stop offset="100%" stop-color="{t['emerald']}" />
    </linearGradient>
  </defs>
  <style>
    .title {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif; font-weight: 700; }}
    .mono {{ font-family: 'SFMono-Regular', Consolas, Menlo, monospace; font-weight: 500; }}
  </style>
  <rect x="0.75" y="0.75" width="988.5" height="234.5" rx="12" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.5" />
  <rect x="34" y="16" width="110" height="3" rx="1.5" fill="url(#actAccent-{theme_name})" />
  <text x="34" y="40" font-size="16" fill="{t['text']}" class="title">Public Contribution Activity (52 Weeks)</text>
  <text x="956" y="39" text-anchor="end" font-size="11.5" fill="{t['muted']}" class="mono">{metrics['contributions_year']} contributions • {metrics['active_days_year']} active days • longest 12m streak {metrics['longest_streak_year']}d</text>
  <line x1="34" y1="54" x2="956" y2="54" stroke="{t['border']}" stroke-width="1" />
{chr(10).join(cells)}
  <text x="34" y="216" font-size="10.5" fill="{t['muted']}" class="mono">Source: GitHub GraphQL contributionCalendar ({escape(metrics['updated_utc'])})</text>
  <text x="795" y="216" text-anchor="end" font-size="10.5" fill="{t['muted']}" class="mono">Less</text>
{chr(10).join(legend_cells)}
  <text x="892" y="216" font-size="10.5" fill="{t['muted']}" class="mono">More</text>
</svg>
"""


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    user = fetch_github_stats(USERNAME)
    metrics = compute_metrics(user)

    for theme_name in ("dark", "light"):
        (OUT_DIR / f"github-stats-{theme_name}.svg").write_text(
            render_stats_card(metrics, theme_name), encoding="utf-8"
        )
        (OUT_DIR / f"top-langs-{theme_name}.svg").write_text(
            render_langs_card(metrics, theme_name), encoding="utf-8"
        )
        (OUT_DIR / f"activity-{theme_name}.svg").write_text(
            render_activity_card(metrics, theme_name), encoding="utf-8"
        )

    print(
        f"Generated 6 stats SVGs for @{metrics['login']}: "
        f"{metrics['public_repos']} public repos, {metrics['total_stars']} stars, "
        f"{metrics['contributions_year']} contributions (12m)"
    )


if __name__ == "__main__":
    main()

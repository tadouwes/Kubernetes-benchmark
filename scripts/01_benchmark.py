"""
KUBERNETES ENGINEERING BENCHMARK
================================
This script pulls real data from the Kubernetes GitHub repo and computes
engineering performance metrics — the kind of analysis that Navigara automates.

HOW TO USE:
1. Create a GitHub Personal Access Token:
   - Go to https://github.com/settings/tokens
   - Click "Generate new token (classic)"
   - Give it a name like "k8s-benchmark"
   - Check ONLY "public_repo" scope (you don't need anything else)
   - Copy the token

2. Set your token:
   - Option A: Set environment variable: export GITHUB_TOKEN=your_token_here
   - Option B: Paste it directly into the TOKEN variable below

3. Run: python3 benchmark.py

4. Output: charts/ folder with PNG images + summary_stats.json

WHAT THIS MEASURES (and why it matters):
- PR Lead Time: How long from opening a PR to merging it. Tells you how fast
  the team can ship. Long tail = bottlenecks or stale PRs.
- PR Size: How many lines changed per PR. Smaller PRs = better review quality.
  Giant PRs are a red flag — they're hard to review and more likely to have bugs.
- Review Engagement: How many comments per PR. Low comments could mean
  rubber-stamping. Very high could mean unclear requirements or contention.
- Contributor Concentration: Who's doing the work? If 3 people account for
  80% of commits, you have a bus factor problem.
- Commit Patterns: When do people work? Weekend commits in a corporate repo
  might signal burnout or timezone-distributed teams.
- Release Cadence: How often do they ship? Regular releases = mature process.
"""

import requests
import json
import time
import os
from datetime import datetime, timedelta
from collections import defaultdict

# ============================================================
# CONFIGURATION — Change these if you want
# ============================================================

# Your GitHub token (Option B: paste directly here)
TOKEN = os.environ.get("GITHUB_TOKEN", "YOUR_TOKEN_HERE")

# Which repo to analyze
REPO_OWNER = "kubernetes"
REPO_NAME = "kubernetes"

# How much data to pull (more = slower but richer)
PR_PAGES = 5        # 5 pages x 100 = 500 PRs
COMMIT_PAGES = 3    # 3 pages x 100 = 300 commits
PR_DETAIL_LIMIT = 50  # Fetch detailed stats for this many individual PRs
                      # (each one costs an API call, but gives additions/deletions)

# ============================================================
# SETUP
# ============================================================

BASE_URL = "https://api.github.com"
REPO = f"{REPO_OWNER}/{REPO_NAME}"

HEADERS = {
    "Accept": "application/vnd.github.v3+json",
}
if TOKEN and TOKEN != "YOUR_TOKEN_HERE":
    HEADERS["Authorization"] = f"token {TOKEN}"
    print(f"✓ Using authenticated requests (5000 req/hr limit)")
else:
    print("⚠ No token set — limited to 60 requests/hour")
    print("  Set GITHUB_TOKEN env variable or edit TOKEN in this script")
    print()

def api_get(endpoint, params=None):
    """Make a GitHub API request with rate limit handling."""
    url = f"{BASE_URL}{endpoint}"
    r = requests.get(url, headers=HEADERS, params=params)
    
    # Check rate limit
    remaining = r.headers.get('X-RateLimit-Remaining', '?')
    if r.status_code == 403 and 'rate limit' in r.text.lower():
        reset_time = int(r.headers.get('X-RateLimit-Reset', 0))
        wait = reset_time - int(time.time()) + 1
        print(f"  ⚠ Rate limited. Waiting {wait}s...")
        time.sleep(max(wait, 1))
        return api_get(endpoint, params)
    
    if r.status_code != 200:
        print(f"  Error {r.status_code}: {r.text[:100]}")
        return None
    
    return r.json()


# ============================================================
# STEP 1: REPO OVERVIEW
# ============================================================
print(f"\n{'='*60}")
print(f"BENCHMARKING: {REPO}")
print(f"{'='*60}")

print("\n[1/6] Fetching repo info...")
repo_info = api_get(f"/repos/{REPO}")
if repo_info:
    print(f"  Stars: {repo_info['stargazers_count']:,}")
    print(f"  Forks: {repo_info['forks_count']:,}")
    print(f"  Open Issues: {repo_info['open_issues_count']:,}")
    print(f"  Language: {repo_info['language']}")


# ============================================================
# STEP 2: PULL REQUESTS (the core of most engineering metrics)
# ============================================================
print(f"\n[2/6] Fetching closed/merged PRs ({PR_PAGES} pages)...")
all_prs = []
for page in range(1, PR_PAGES + 1):
    data = api_get(f"/repos/{REPO}/pulls", {
        'state': 'closed',
        'per_page': 100,
        'page': page,
        'sort': 'updated',
        'direction': 'desc'
    })
    if not data:
        break
    all_prs.extend(data)
    print(f"  Page {page}: {len(data)} PRs")
    time.sleep(0.5)  # Be polite to the API

# Filter to only merged PRs (closed but not merged = abandoned/rejected)
merged_prs = [pr for pr in all_prs if pr.get('merged_at')]
print(f"  Total fetched: {len(all_prs)}, Merged: {len(merged_prs)}")

# Fetch detailed stats for a subset of PRs
# The list endpoint doesn't include additions/deletions — you need individual PR endpoints
print(f"\n  Fetching detailed stats for {min(PR_DETAIL_LIMIT, len(merged_prs))} PRs...")
detailed_prs = []
for i, pr in enumerate(merged_prs[:PR_DETAIL_LIMIT]):
    detail = api_get(f"/repos/{REPO}/pulls/{pr['number']}")
    if detail:
        detailed_prs.append(detail)
    if (i + 1) % 10 == 0:
        print(f"    {i+1}/{min(PR_DETAIL_LIMIT, len(merged_prs))} done")
    time.sleep(0.3)

# Compute PR metrics
pr_metrics = []
for pr in detailed_prs:
    created = datetime.strptime(pr['created_at'], '%Y-%m-%dT%H:%M:%SZ')
    merged = datetime.strptime(pr['merged_at'], '%Y-%m-%dT%H:%M:%SZ')
    
    pr_metrics.append({
        'number': pr['number'],
        'title': pr['title'][:80],
        'author': pr['user']['login'],
        'created_at': pr['created_at'],
        'merged_at': pr['merged_at'],
        'lead_time_hours': (merged - created).total_seconds() / 3600,
        'additions': pr.get('additions', 0),
        'deletions': pr.get('deletions', 0),
        'changed_files': pr.get('changed_files', 0),
        'total_changes': pr.get('additions', 0) + pr.get('deletions', 0),
        'comments': pr.get('comments', 0),
        'review_comments': pr.get('review_comments', 0),
    })

print(f"  ✓ {len(pr_metrics)} PRs with full metrics")


# ============================================================
# STEP 3: COMMITS
# ============================================================
print(f"\n[3/6] Fetching recent commits ({COMMIT_PAGES} pages)...")
all_commits = []
for page in range(1, COMMIT_PAGES + 1):
    data = api_get(f"/repos/{REPO}/commits", {
        'per_page': 100,
        'page': page
    })
    if not data:
        break
    all_commits.extend(data)
    print(f"  Page {page}: {len(data)} commits")
    time.sleep(0.5)

print(f"  ✓ {len(all_commits)} commits fetched")


# ============================================================
# STEP 4: CONTRIBUTORS
# ============================================================
print(f"\n[4/6] Fetching top contributors...")
contributors = api_get(f"/repos/{REPO}/contributors", {'per_page': 50})
if contributors:
    print(f"  ✓ {len(contributors)} contributors fetched")
    # Show top 5
    for c in contributors[:5]:
        print(f"    {c['login']}: {c['contributions']:,} commits")


# ============================================================
# STEP 5: RELEASES
# ============================================================
print(f"\n[5/6] Fetching releases...")
releases = api_get(f"/repos/{REPO}/releases", {'per_page': 30})
if releases:
    print(f"  ✓ {len(releases)} releases fetched")
    stable = [r for r in releases if not r['prerelease']]
    pre = [r for r in releases if r['prerelease']]
    print(f"    Stable: {len(stable)}, Pre-release: {len(pre)}")


# ============================================================
# STEP 6: COMPUTE SUMMARY METRICS
# ============================================================
print(f"\n[6/6] Computing metrics...")

import statistics

lead_times_hours = [p['lead_time_hours'] for p in pr_metrics]
lead_times_days = [lt / 24 for lt in lead_times_hours]
total_changes = [p['total_changes'] for p in pr_metrics if p['total_changes'] > 0]
review_comments = [p['review_comments'] for p in pr_metrics]
general_comments = [p['comments'] for p in pr_metrics]

summary = {
    'repo': f"{REPO_OWNER}/{REPO_NAME}",
    'stars': repo_info['stargazers_count'] if repo_info else 0,
    'forks': repo_info['forks_count'] if repo_info else 0,
    'prs_analyzed': len(pr_metrics),
    
    # VELOCITY METRICS
    'median_lead_time_days': round(statistics.median(lead_times_days), 1) if lead_times_days else 0,
    'mean_lead_time_days': round(statistics.mean(lead_times_days), 1) if lead_times_days else 0,
    'p90_lead_time_days': round(sorted(lead_times_days)[int(len(lead_times_days) * 0.9)] if lead_times_days else 0, 1),
    'p10_lead_time_days': round(sorted(lead_times_days)[int(len(lead_times_days) * 0.1)] if lead_times_days else 0, 1),
    
    # SIZE METRICS
    'median_pr_size': round(statistics.median(total_changes), 0) if total_changes else 0,
    'mean_pr_size': round(statistics.mean(total_changes), 0) if total_changes else 0,
    'prs_under_50_lines': sum(1 for t in total_changes if t <= 50),
    'prs_over_500_lines': sum(1 for t in total_changes if t > 500),
    
    # QUALITY / REVIEW METRICS
    'avg_review_comments': round(statistics.mean(review_comments), 1) if review_comments else 0,
    'avg_general_comments': round(statistics.mean(general_comments), 1) if general_comments else 0,
    'prs_with_zero_review_comments': sum(1 for r in review_comments if r == 0),
    
    # CONTRIBUTOR METRICS
    'top_contributors': len(contributors) if contributors else 0,
    'top5_total': sum(c['contributions'] for c in contributors[:5]) if contributors else 0,
    'all_total': sum(c['contributions'] for c in contributors) if contributors else 0,
    
    # RELEASE METRICS  
    'total_releases': len(releases) if releases else 0,
    'stable_releases': len([r for r in releases if not r['prerelease']]) if releases else 0,
}

if summary['all_total'] > 0:
    summary['top5_pct'] = round(summary['top5_total'] / summary['all_total'] * 100, 1)

# Print summary
print(f"\n{'='*60}")
print("RESULTS SUMMARY")
print(f"{'='*60}")
print(f"\nVELOCITY:")
print(f"  Median PR lead time: {summary['median_lead_time_days']} days")
print(f"  Mean PR lead time:   {summary['mean_lead_time_days']} days")
print(f"  P10 (fastest 10%):   {summary['p10_lead_time_days']} days")
print(f"  P90 (slowest 10%):   {summary['p90_lead_time_days']} days")

print(f"\nPR SIZE:")
print(f"  Median: {summary['median_pr_size']:.0f} lines changed")
print(f"  Mean:   {summary['mean_pr_size']:.0f} lines changed")
print(f"  Small PRs (≤50 lines): {summary['prs_under_50_lines']}/{len(total_changes)}")
print(f"  Large PRs (>500 lines): {summary['prs_over_500_lines']}/{len(total_changes)}")

print(f"\nREVIEW ENGAGEMENT:")
print(f"  Avg review comments: {summary['avg_review_comments']}")
print(f"  Avg general comments: {summary['avg_general_comments']}")
print(f"  PRs with 0 review comments: {summary['prs_with_zero_review_comments']}/{len(review_comments)}")

if contributors:
    print(f"\nCONTRIBUTOR CONCENTRATION:")
    print(f"  Top 5 contributors = {summary.get('top5_pct', 'N/A')}% of all commits (from top 50 sampled)")

print(f"\nRELEASE CADENCE:")
print(f"  {summary['total_releases']} releases ({summary['stable_releases']} stable)")


# ============================================================
# SAVE DATA
# ============================================================
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, 'data')
os.makedirs(DATA_DIR, exist_ok=True)

# Save raw data for chart generation
output_data = {
    'summary': summary,
    'pr_metrics': pr_metrics,
    'commits': [{
        'sha': c['sha'][:8],
        'author': c.get('author', {}).get('login', 'unknown') if c.get('author') else 'unknown',
        'date': c.get('commit', {}).get('author', {}).get('date', ''),
        'message': c.get('commit', {}).get('message', '')[:100],
    } for c in all_commits],
    'contributors': [{'login': c['login'], 'contributions': c['contributions']} 
                     for c in (contributors or [])],
    'releases': [{'tag': r['tag_name'], 'date': r['published_at'], 'prerelease': r['prerelease']} 
                 for r in (releases or [])],
}

with open(os.path.join(DATA_DIR, 'k8s_benchmark_data.json'), 'w') as f:
    json.dump(output_data, f, indent=2)

with open(os.path.join(DATA_DIR, 'summary_stats.json'), 'w') as f:
    json.dump(summary, f, indent=2)

print(f"\n✓ Data saved to data/k8s_benchmark_data.json")
print(f"✓ Summary saved to data/summary_stats.json")
print(f"\nNext step: Run 'python3 charts.py' to generate visualizations")

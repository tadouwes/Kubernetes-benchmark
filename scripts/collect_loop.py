"""
collect_loop.py — Continuous data collection loop
===================================================
Runs 03_pull_history.py repeatedly, sleeping between runs
to respect GitHub's unauthenticated rate limit (60 req/hr).

Usage: python3 scripts/collect_loop.py
  (leave running while away — Ctrl+C to stop)
"""

import subprocess, sys, os, time, json
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HISTORY_SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '03_pull_history.py')
DATA_FILE = os.path.join(ROOT, 'data', 'k8s_benchmark_data.json')
BASE = 'https://api.github.com'
H = {'Accept': 'application/vnd.github.v3+json'}

def get_data_counts():
    try:
        with open(DATA_FILE) as f:
            data = json.load(f)
        return len(data.get('pr_metrics', [])), len(data.get('commits', []))
    except:
        return 0, 0

def all_exhausted():
    """Check if all windows are exhausted."""
    try:
        with open(DATA_FILE) as f:
            data = json.load(f)
        progress = data.get('_pull_progress', {})
        if not progress:
            return False
        return all(v.get('exhausted', False) for v in progress.values()) and len(progress) >= 25
    except:
        return False

def get_rate_info():
    """Returns (remaining, seconds_until_reset)."""
    try:
        r = requests.get(f'{BASE}/rate_limit', headers=H)
        rl = r.json()['rate']
        remaining = rl['remaining']
        reset_at = rl['reset']
        wait = max(reset_at - int(time.time()) + 5, 10)
        return remaining, wait
    except:
        return 0, 3600

def main():
    run = 0
    print("=" * 60)
    print("K8s Benchmark — Continuous Data Collection")
    print("=" * 60)
    print("Press Ctrl+C to stop.\n")

    while True:
        run += 1
        prs, commits = get_data_counts()
        remaining, wait = get_rate_info()

        print(f"\n--- Run #{run} | {prs} PRs, {commits} commits | {remaining} API requests available ---")

        if all_exhausted():
            print("All time windows exhausted — no more data to pull.")
            break

        if remaining < 10:
            mins = wait // 60
            print(f"Rate limited ({remaining} remaining). Sleeping {mins}m {wait % 60}s until reset...")
            time.sleep(wait)
            continue

        # Run the history pull script
        result = subprocess.run(
            [sys.executable, HISTORY_SCRIPT],
            capture_output=True, text=True
        )
        print(result.stdout)
        if result.stderr and 'RequestsDependencyWarning' not in result.stderr:
            print(result.stderr)

        # Check results
        new_prs, new_commits = get_data_counts()
        added_prs = new_prs - prs
        added_commits = new_commits - commits
        print(f"Added +{added_prs} PRs, +{added_commits} commits (total: {new_prs} PRs, {new_commits} commits)")

        # Wait for rate limit to reset
        remaining, wait = get_rate_info()
        if remaining < 5:
            mins = wait // 60
            print(f"Sleeping {mins}m {wait % 60}s until rate limit resets...")
            time.sleep(wait)
        else:
            time.sleep(5)

    prs, commits = get_data_counts()
    print(f"\nDone! Final dataset: {prs} PRs, {commits} commits")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        prs, commits = get_data_counts()
        print(f"\n\nStopped. Dataset: {prs} PRs, {commits} commits")

"""
03_pull_history.py — Distributed historical data pull
=====================================================
Samples PRs and commits across 6-month windows from 2014-2026.
Uses the GitHub Search API to find merged PRs per time window,
then enriches each with full detail.

Run repeatedly — each run fills in more data by paginating through
search results. Tracks progress in the data file.
"""

import requests, json, time, os
from datetime import datetime, timedelta

# CONFIG
BASE = 'https://api.github.com'
REPO = 'kubernetes/kubernetes'
H = {'Accept': 'application/vnd.github.v3+json'}
# To use auth: H['Authorization'] = 'token YOUR_GITHUB_TOKEN'

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(ROOT, 'data', 'k8s_benchmark_data.json')
SLEEP = 1.3


def main():
    with open(DATA_FILE) as f:
        data = json.load(f)

    existing_prs = set(p['number'] for p in data['pr_metrics'])
    existing_commits = set(c['sha'] for c in data['commits'])

    # Track pagination progress per window
    progress = data.get('_pull_progress', {})

    rl = requests.get(f'{BASE}/rate_limit', headers=H).json()
    remaining = rl['rate']['remaining']
    print(f'Available: {remaining} requests')
    print(f'Current: {len(data["pr_metrics"])} PRs, {len(data["commits"])} commits\n')

    if remaining < 5:
        reset = datetime.fromtimestamp(rl['rate']['reset'])
        print(f'Not enough requests. Resets at {reset}')
        return

    # Generate windows — set ONLY_2026=True to focus on 2026 data
    ONLY_2026 = True

    windows = []
    if ONLY_2026:
        # One month windows for finer granularity in 2026
        for month in range(1, 4):  # Jan, Feb, Mar 2026
            s = datetime(2026, month, 1)
            if month < 12:
                e = datetime(2026, month + 1, 1) - timedelta(days=1)
            else:
                e = datetime(2026, 12, 31)
            windows.append((s, e))
    else:
        for year in range(2014, 2027):
            for half in [1, 7]:
                s = datetime(year, half, 1)
                e = s + timedelta(days=182)
                if s < datetime(2026, 4, 1):
                    windows.append((s, e))

    # Sort windows by least-progressed first (to spread data evenly)
    def window_key(w):
        key = f'{w[0].strftime("%Y-%m")}'
        return progress.get(key, {}).get('page', 1)

    windows.sort(key=window_key)

    budget = remaining - 3
    new_prs = 0
    new_commits = 0

    print(f'Windows: {len(windows)}, Budget: {budget} requests\n')

    for i, (since, until) in enumerate(windows):
        if budget < 3:
            print('Low on requests. Stopping.')
            break

        period = f'{since.strftime("%Y-%m")} → {until.strftime("%Y-%m")}'
        window_key_str = since.strftime("%Y-%m")

        # Get current page for this window
        wp = progress.get(window_key_str, {'page': 1, 'exhausted': False})
        if wp.get('exhausted'):
            continue

        page = wp['page']

        # Search for merged PRs in this window
        q = f'repo:{REPO} is:pr is:merged merged:{since.strftime("%Y-%m-%d")}..{until.strftime("%Y-%m-%d")}'
        r = requests.get(f'{BASE}/search/issues', headers=H,
                        params={'q': q, 'sort': 'comments', 'per_page': 30, 'page': page})
        budget -= 1
        time.sleep(SLEEP)

        if r.status_code == 422:
            # GitHub Search API only allows first 1000 results
            wp['exhausted'] = True
            progress[window_key_str] = wp
            continue

        if r.status_code != 200:
            if r.status_code == 403:
                print('Rate limited. Stopping.')
                break
            continue

        search = r.json()
        total = search.get('total_count', 0)
        items = search.get('items', [])

        if not items:
            wp['exhausted'] = True
            progress[window_key_str] = wp
            continue

        # Enrich PRs from search results
        pr_added = 0
        for item in items:
            if item['number'] in existing_prs or budget < 2:
                continue

            r2 = requests.get(f'{BASE}/repos/{REPO}/pulls/{item["number"]}', headers=H)
            budget -= 1
            time.sleep(SLEEP)

            if r2.status_code != 200:
                continue

            pr = r2.json()
            entry = {
                'number': pr['number'],
                'title': pr['title'][:120],
                'user': pr['user']['login'],
                'created': pr['created_at'],
                'merged': pr.get('merged_at'),
                'closed': pr.get('closed_at'),
                'additions': pr.get('additions', 0),
                'deletions': pr.get('deletions', 0),
                'changed_files': pr.get('changed_files', 0),
                'comments': pr.get('comments', 0),
                'review_comments': pr.get('review_comments', 0),
                'labels': [l['name'] for l in pr.get('labels', [])],
                'milestone': pr.get('milestone', {}).get('title') if pr.get('milestone') else None,
                'author_association': pr.get('author_association', ''),
                'base_branch': pr.get('base', {}).get('ref', ''),
                'total_changes': pr.get('additions', 0) + pr.get('deletions', 0),
                'lead_time_hours': None,
            }
            if pr.get('merged_at') and pr.get('created_at'):
                entry['lead_time_hours'] = (
                    datetime.strptime(pr['merged_at'], '%Y-%m-%dT%H:%M:%SZ') -
                    datetime.strptime(pr['created_at'], '%Y-%m-%dT%H:%M:%SZ')
                ).total_seconds() / 3600

            data['pr_metrics'].append(entry)
            existing_prs.add(pr['number'])
            pr_added += 1
            new_prs += 1

        # Advance page for next run
        wp['page'] = page + 1
        if len(items) < 30:
            wp['exhausted'] = True
        progress[window_key_str] = wp

        # Pull commits for this window (only on first page)
        c_added = 0
        if page == 1 and budget > 1:
            r3 = requests.get(f'{BASE}/repos/{REPO}/commits', headers=H, params={
                'since': since.strftime('%Y-%m-%dT00:00:00Z'),
                'until': until.strftime('%Y-%m-%dT00:00:00Z'),
                'per_page': 10
            })
            budget -= 1
            time.sleep(SLEEP)

            if r3.status_code == 200:
                for c in r3.json():
                    sha = c['sha'][:8]
                    if sha not in existing_commits:
                        data['commits'].append({
                            'sha': sha,
                            'author': (c.get('author', {}).get('login', c['commit']['author']['name'])
                                      if c.get('author') else c['commit']['author']['name']),
                            'date': c['commit']['author']['date'],
                            'message': c['commit']['message'][:200],
                        })
                        existing_commits.add(sha)
                        c_added += 1
                        new_commits += 1

        print(f'[{i+1}] {period} (p{page}): '
              f'{total} total, +{pr_added} PRs, +{c_added} commits ({budget} left)')

        if budget < 3:
            print('Low on requests. Stopping.')
            break

    # Save
    data['_pull_progress'] = progress
    data['summary']['pr_count'] = len(data['pr_metrics'])
    data['summary']['commit_count'] = len(data['commits'])
    data['summary']['pulled_at'] = datetime.now().isoformat()

    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=2)

    print(f'\n✓ +{new_prs} PRs, +{new_commits} commits')
    print(f'  Total: {len(data["pr_metrics"])} PRs, {len(data["commits"])} commits')
    print(f'  Run again to keep filling in history.')


if __name__ == '__main__':
    main()

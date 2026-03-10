"""
02_enrich_prs.py — Enrich PRs with detailed data
=================================================
The /pulls list endpoint only returns basic metadata.
This script calls /pulls/{number} for each PR to get:
  - additions, deletions, changed_files
  - comments, review_comments
  - labels, milestone
  - author_association, base_branch

Run repeatedly — it picks up where it left off.
Rate limit: 60 req/hr unauthenticated.
"""

import requests, json, time, os
from datetime import datetime

# CONFIG
BASE = 'https://api.github.com'
REPO = 'kubernetes/kubernetes'
H = {'Accept': 'application/vnd.github.v3+json'}
# To use auth: H['Authorization'] = 'token YOUR_GITHUB_TOKEN'

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(ROOT, 'data', 'k8s_benchmark_data.json')
SLEEP = 1.2  # seconds between requests

def main():
    with open(DATA_FILE) as f:
        data = json.load(f)
    
    # Find PRs missing detail (additions == 0 and deletions == 0)
    needs_enrichment = [
        p for p in data['pr_metrics']
        if p.get('additions', 0) == 0 and p.get('deletions', 0) == 0
    ]
    
    rl = requests.get(f'{BASE}/rate_limit', headers=H).json()
    remaining = rl['rate']['remaining']
    
    print(f'PRs needing enrichment: {len(needs_enrichment)}')
    print(f'API requests available: {remaining}')
    
    batch = min(len(needs_enrichment), remaining - 2)
    print(f'Will enrich {batch} PRs\n')
    
    count = 0
    for i in range(batch):
        pr_entry = needs_enrichment[i]
        num = pr_entry['number']
        
        r = requests.get(f'{BASE}/repos/{REPO}/pulls/{num}', headers=H)
        if r.status_code != 200:
            print(f'  Error {r.status_code} for PR #{num}')
            continue
        
        pr = r.json()
        
        # Update the entry in place
        pr_entry['additions'] = pr.get('additions', 0)
        pr_entry['deletions'] = pr.get('deletions', 0)
        pr_entry['changed_files'] = pr.get('changed_files', 0)
        pr_entry['comments'] = pr.get('comments', 0)
        pr_entry['review_comments'] = pr.get('review_comments', 0)
        pr_entry['labels'] = [l['name'] for l in pr.get('labels', [])]
        pr_entry['milestone'] = pr.get('milestone', {}).get('title') if pr.get('milestone') else None
        pr_entry['author_association'] = pr.get('author_association', '')
        pr_entry['base_branch'] = pr.get('base', {}).get('ref', '')
        pr_entry['total_changes'] = pr.get('additions', 0) + pr.get('deletions', 0)
        
        count += 1
        if count % 10 == 0:
            print(f'  {count}/{batch} enriched')
            # Save incrementally
            with open(DATA_FILE, 'w') as f:
                json.dump(data, f, indent=2)
        
        time.sleep(SLEEP)
    
    # Final save
    data['summary']['pulled_at'] = datetime.now().isoformat()
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=2)
    
    print(f'\n✓ Enriched {count} PRs. {len(needs_enrichment) - count} remaining.')
    print(f'  Run again to continue.')

if __name__ == '__main__':
    main()

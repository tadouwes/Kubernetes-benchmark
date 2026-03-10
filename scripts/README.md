# K8s Engineering Benchmark — Navigara Interview Project

## What This Is

A benchmark analysis of the **kubernetes/kubernetes** GitHub repo, built to demonstrate Navigara's 5 measurement dimensions (Output, Quality, Velocity, Alignment, AI Impact) using only public GitHub API data. The point: show what you *can* measure from raw data, and where the gaps are that Navigara fills.

## Pipeline (How It Works)

```
GitHub REST API  →  Python Scripts  →  JSON Data  →  Charts (matplotlib)  →  Deck (pptxgenjs)
```

### Step 1: Pull Data (`scripts/01_benchmark.py`)
- Connects to GitHub REST API (no auth = 60 req/hr)
- Pulls: PRs (merged, closed), commits, contributors, releases
- Initial pull: 185 PRs, 100 commits, 23 contributors, 20 releases
- Saves raw data to `data/benchmark_data.json`

### Step 2: Enrich PRs (`scripts/02_enrich_prs.py`)
- The list endpoint doesn't return PR detail (additions, deletions, files, review comments)
- This script calls `/repos/.../pulls/{number}` for each PR individually
- Rate limited: runs in batches of ~50, save incrementally
- Adds: additions, deletions, changed_files, comments, review_comments, labels, milestone

### Step 3: Pull History (`scripts/03_pull_history.py`)
- Distributes pulls across 6-month windows from 2014-2026
- Uses GitHub Search API to find merged PRs per window
- Pulls ~3 PRs and ~10 commits per window
- Enriches each PR with full detail
- Run repeatedly — each run fills in more history

### Step 4: Generate Charts (`scripts/04_charts.py`)
- Reads enriched data
- Generates 5 charts aligned to Navigara's dimensions:
  1. Coding Output — PR speed breakdown
  2. Quality — Time in review distribution
  3. Velocity — Contributor concentration + bot ratio
  4. Alignment — "?" placeholder (can't measure from GitHub)
  5. AI Impact — "?" placeholder (can't measure from GitHub)
- Also generates pipeline architecture diagram

### Step 5: Build Deck (`scripts/05_build_deck.js`)
- Uses pptxgenjs (Node.js) to assemble slides
- 8 slides: Title → Pipeline → Output → Quality → Velocity → Alignment+AI → Navigara → Social Proof
- Embeds chart PNGs into slides

## What Data We Pulled

### Per PR (157 enriched):
| Field | Source | What It Tells You |
|-------|--------|-------------------|
| `number`, `title`, `user` | PR metadata | Who submitted what |
| `created`, `merged`, `closed` | Timestamps | Lead time calculation |
| `lead_time_hours` | Computed | Time from PR open → merge |
| `additions`, `deletions` | Individual PR endpoint | PR size (lines changed) |
| `changed_files` | Individual PR endpoint | Scope of change |
| `comments` | Individual PR endpoint | General discussion |
| `review_comments` | Individual PR endpoint | Code review engagement |
| `labels` | PR metadata | Work classification (kind/feature, kind/cleanup, SIG tags) |
| `milestone` | PR metadata | Release targeting |
| `author_association` | PR metadata | MEMBER vs CONTRIBUTOR |
| `base_branch` | PR metadata | Target branch |

### Per Commit (260):
| Field | Source |
|-------|--------|
| `sha` | Commit ID |
| `author` | Who committed |
| `date` | When |
| `message` | Commit message (first 200 chars) |

### Contributors (100):
| Field | Source |
|-------|--------|
| `login` | GitHub username |
| `contributions` | All-time commit count |
| `type` | User or Bot |

### Repo Stats:
- `weekly_commit_activity` — 52 weeks of weekly commit totals + daily breakdown
- `punch_card` — commits by day-of-week × hour-of-day (168 entries)
- `code_frequency` — weekly additions/deletions over repo lifetime

## Mapping to Navigara's 5 Dimensions

| Dimension | Can Measure? | What We Have | What's Missing |
|-----------|-------------|--------------|----------------|
| **Output** | ✅ Yes | PRs merged, commit counts, release cadence, throughput over time | Whether output is productive vs. just volume |
| **Quality** | ⚠️ Partial | Review comments, PR size, time-in-review, label classification | Code quality trends, rework rate, change failure rate |
| **Velocity** | ⚠️ Partial | Contributor concentration, bot ratio, PR complexity proxy | Story points, code difficulty scoring, intent classification |
| **Alignment** | ❌ No | Labels give SIG/area tags | Mapping to business goals, roadmap connection |
| **AI Impact** | ❌ No | Nothing | Before/after baselines, AI-assisted commit detection |

## Rate Limiting

- Unauthenticated: 60 requests/hour
- Each enriched PR = 1 request
- Search API: 10 requests/minute
- To pull faster: add a GitHub Personal Access Token (5,000 req/hr)

## Files

```
k8s-benchmark/
├── README.md                    ← This file
├── scripts/
│   ├── 01_benchmark.py          ← Initial data pull
│   ├── 02_enrich_prs.py         ← Enrich PRs with detail
│   ├── 03_pull_history.py       ← Distributed historical pull
│   ├── 04_charts.py             ← Generate charts
│   └── 05_build_deck.js         ← Build PowerPoint
├── data/
│   └── k8s_benchmark_data.json  ← All collected data
├── charts/                      ← Generated chart PNGs
└── deck/                        ← Generated PPTX files
```

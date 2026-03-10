"""
Kubernetes Engineering Benchmark — Streamlit Dashboard
======================================================
Navigara-style analysis across 5 dimensions:
  1. Coding Output
  2. Quality
  3. Velocity
  4. Alignment
  5. AI Impact
"""

import streamlit as st
import plotly.io as pio
pio.json.config.default_engine = "json"  # avoid orjson conflict
import plotly.express as px
import plotly.graph_objects as go
import json
import statistics
from datetime import datetime
from collections import Counter, defaultdict
import os

# ─── CONFIG ──────────────────────────────────────────────────────────
ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(ROOT, "data", "k8s_benchmark_data.json")

st.set_page_config(
    page_title="K8s Engineering Benchmark",
    page_icon="⎈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── LOAD DATA ───────────────────────────────────────────────────────
@st.cache_data
def load_data():
    with open(DATA_FILE) as f:
        data = json.load(f)
    prs = data["pr_metrics"]
    # Parse dates
    for p in prs:
        m = p.get("merged") or p.get("merged_at") or ""
        p["_merged_date"] = m[:10] if m else None
        p["_year"] = int(m[:4]) if m and len(m) >= 4 else None
        p["_month"] = m[:7] if m and len(m) >= 7 else None
    return data

data = load_data()
prs_all = data["pr_metrics"]
commits = data.get("commits", [])
contributors = data.get("contributors", [])
releases = data.get("releases", [])

# ─── SIDEBAR ─────────────────────────────────────────────────────────
st.sidebar.title("⎈ K8s Benchmark")
st.sidebar.caption(f"{len(prs_all):,} PRs · {len(set(p.get('user','') for p in prs_all))} authors")

# Year filter — computed here, displayed in main section below
years = sorted(set(p["_year"] for p in prs_all if p["_year"]))
year_options = [str(y) for y in years]
default_idx = year_options.index("2026") if "2026" in year_options else len(year_options) - 1

# SIG filter stays in sidebar
# (year filter will be placed in main content area)

st.sidebar.divider()

# ─── MAIN: YEAR SELECTOR + CUSTOM DATE RANGE ────────────────────────
all_months_available = sorted(set(p["_month"] for p in prs_all if p.get("_month")))

yr_col, cb_col, from_col, to_col = st.columns([4, 1.5, 1.5, 1.5])

with yr_col:
    selected_year = st.pills("Year", year_options, default="2026" if "2026" in year_options else year_options[-1])
    if selected_year is None:
        selected_year = "2026" if "2026" in year_options else year_options[-1]

with cb_col:
    use_range = st.checkbox("Custom range", value=False)

with from_col:
    if use_range:
        from_month = st.selectbox("From", all_months_available, index=0)

with to_col:
    if use_range:
        default_to = len(all_months_available) - 1
        to_month = st.selectbox("To", all_months_available, index=default_to)

if use_range:
    prs = [p for p in prs_all if p.get("_month") and from_month <= p["_month"] <= to_month]
else:
    prs = [p for p in prs_all if p["_year"] == int(selected_year)]

st.sidebar.metric("PRs in view", f"{len(prs):,}")
st.sidebar.metric("Unique authors", len(set(p.get("user", "") for p in prs)))

# ─── TABS ────────────────────────────────────────────────────────────
tab0, tab1, tab2, tab3, tab4 = st.tabs([
    "🔧 Pipeline",
    "📊 Coding Output",
    "✅ PR Review",
    "⚡ Lead Time",
    "🎯 Alignment",
])

# =====================================================================
# TAB 0: PIPELINE
# =====================================================================
with tab0:
    st.header("Pipeline")
    st.caption("How the benchmark data flows from source to insight")

    # ── Flow diagram with arrows and boxed sections ──
    box_css = "border: 1px solid #444; border-radius: 10px; padding: 16px 12px;"
    arrow_style = '<div style="display:flex;align-items:center;justify-content:center;height:100%;min-height:200px;font-size:2rem;color:#6b7280;">→</div>'

    p1, a1, p2, a2, p3, a3, p4 = st.columns([3, 0.5, 3, 0.5, 3, 0.5, 3])

    with p1:
        with st.container(border=True):
            st.markdown("#### 🟦 GitHub REST API")
            st.markdown("[kubernetes/kubernetes](https://github.com/kubernetes/kubernetes)")
            st.markdown(
                "[/repos/.../pulls](https://api.github.com/repos/kubernetes/kubernetes/pulls?state=closed)  \n"
                "[/repos/.../commits](https://api.github.com/repos/kubernetes/kubernetes/commits)  \n"
                "[/repos/.../releases](https://api.github.com/repos/kubernetes/kubernetes/releases)  \n"
                "[/repos/.../contributors](https://api.github.com/repos/kubernetes/kubernetes/contributors)"
            )
            st.caption("JSON")

    with a1:
        st.markdown(arrow_style, unsafe_allow_html=True)

    with p2:
        with st.container(border=True):
            st.markdown("#### 🟪 Python Processing")
            st.markdown("**benchmark.py**")
            st.code(
                "lead_time = merged_at - created_at\n"
                "review_depth = review_comments/PR\n"
                "sig, kind, priority = labels[]\n"
                "author_type = author_association",
                language=None,
            )
            st.caption("metrics")

    with a2:
        st.markdown(arrow_style, unsafe_allow_html=True)

    with p3:
        with st.container(border=True):
            st.markdown("#### 🟩 Visualization")
            st.code(
                "Lead time buckets + box plots\n"
                "Review comments by PR size\n"
                "Top contributors + SIG volume\n"
                "Priority × SIG stacked bars",
                language=None,
            )
            st.caption("dimensions")

    with a3:
        st.markdown(arrow_style, unsafe_allow_html=True)

    with p4:
        with st.container(border=True):
            st.markdown("#### 📊 Signals")
            st.success("**Output** — PRs merged, speed")
            st.warning("**PR Review** — Review window")
            st.info("**Lead Time** — Created → merged")

    st.divider()
    st.subheader("Data Summary")
    d1, d2, d3, d4 = st.columns(4)
    d1.metric("Total PRs Collected", f"{len(prs_all):,}")
    d2.metric("Commits", f"{len(commits):,}")
    d3.metric("Contributors", f"{len(contributors):,}")
    d4.metric("Releases", f"{len(releases):,}")

    prs_2026 = sum(1 for p in prs_all if p.get("_year") == 2026)
    st.info(f"**2026**: All merged PRs collected ({prs_2026:,} PRs, Jan–Mar).  \n**2014–2025**: Sampled ~200 PRs/year for historical context.")

# =====================================================================
# TAB 1: CODING OUTPUT
# =====================================================================
with tab1:
    st.header("Coding Output")
    st.caption("Volume and distribution of engineering work")

    if not prs:
        st.warning("No PRs match the current filters.")
    else:
        # Top metrics
        total_add = sum(p.get("additions", 0) for p in prs)
        total_del = sum(p.get("deletions", 0) for p in prs)
        changes = [p.get("total_changes", 0) for p in prs if p.get("total_changes", 0) > 0]
        authors = set(p.get("user", "") for p in prs)

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("PRs Merged", f"{len(prs):,}")
        c2.metric("Lines Added", f"{total_add:,}")
        c3.metric("Lines Deleted", f"{total_del:,}")
        c4.metric("Unique Authors", f"{len(authors):,}")

        col1, col2 = st.columns(2)

        with col1:
            # PR size distribution table
            if changes:
                bins = {"0–10": 0, "11–100": 0, "101–500": 0,
                        "501–1K": 0, "1K–5K": 0, "5K+": 0}
                for c in changes:
                    if c <= 10: bins["0–10"] += 1
                    elif c <= 100: bins["11–100"] += 1
                    elif c <= 500: bins["101–500"] += 1
                    elif c <= 1000: bins["501–1K"] += 1
                    elif c <= 5000: bins["1K–5K"] += 1
                    else: bins["5K+"] += 1

                st.subheader("PR Size Distribution")
                size_data = []
                for name, count in bins.items():
                    pct = count / len(changes) * 100
                    size_data.append({
                        "Net Change to PR": name,
                        "Count": count,
                        "%": f"{pct:.1f}%",
                        "Median Lines": 0,
                        "Median Lead Time": "",
                    })
                # Fill in median lines and lead time per bucket
                bucket_ranges = [
                    ("0–10", 0, 10),
                    ("11–100", 11, 100),
                    ("101–500", 101, 500),
                    ("501–1K", 501, 1000),
                    ("1K–5K", 1001, 5000),
                    ("5K+", 5001, 999999999),
                ]
                for row, (name, lo, hi) in zip(size_data, bucket_ranges):
                    bucket_prs = [p for p in prs if lo <= p.get("total_changes", 0) <= hi]
                    if bucket_prs:
                        row["Median Lines"] = int(statistics.median(
                            [p.get("total_changes", 0) for p in bucket_prs]))
                        lts = [p["lead_time_hours"] / 24 for p in bucket_prs
                               if p.get("lead_time_hours") and p["lead_time_hours"] > 0]
                        row["Median Lead Time"] = f"{statistics.median(lts):.1f}d" if lts else "—"

                st.dataframe(size_data, hide_index=True)

        with col2:
            # Top contributors
            author_counts = Counter(p.get("user", "") for p in prs)
            top = author_counts.most_common(15)
            fig = px.bar(
                x=[c for _, c in top][::-1],
                y=[a for a, _ in top][::-1],
                orientation="h",
                title="Top 15 Contributors",
                labels={"x": "PRs", "y": "Author"},
                color=[c for _, c in top][::-1],
                color_continuous_scale="Tealgrn",
            )
            fig.update_layout(coloraxis_showscale=False)
            st.plotly_chart(fig, width="stretch")

        # Monthly output
        month_abbr = {"01": "Jan", "02": "Feb", "03": "Mar", "04": "Apr",
                      "05": "May", "06": "Jun", "07": "Jul", "08": "Aug",
                      "09": "Sep", "10": "Oct", "11": "Nov", "12": "Dec"}
        monthly = Counter(p["_month"] for p in prs if p.get("_month"))
        months_sorted = sorted(monthly.keys())
        month_labels = [month_abbr.get(m.split("-")[1], m) for m in months_sorted]
        fig = px.bar(
            x=month_labels, y=[monthly[m] for m in months_sorted],
            title="PRs Merged per Month",
            labels={"x": "Month", "y": "PRs Merged"},
            color_discrete_sequence=["#2dd4bf"],
            text=[monthly[m] for m in months_sorted],
        )
        fig.update_layout(xaxis=dict(tickmode="array", tickvals=month_labels, ticktext=month_labels))
        fig.update_traces(textposition="outside")
        st.plotly_chart(fig, width="stretch")

        # SIG distribution (PR volume by team)
        sig_counts = Counter()
        for p in prs:
            for l in p.get("labels", []):
                if l.startswith("sig/"):
                    sig_counts[l] += 1
        if sig_counts:
            top_sigs = sig_counts.most_common(12)
            fig = px.bar(
                x=[c for _, c in top_sigs][::-1],
                y=[s for s, _ in top_sigs][::-1],
                orientation="h",
                title="PR Volume by SIG",
                labels={"x": "PRs", "y": "SIG"},
                color=[c for _, c in top_sigs][::-1],
                color_continuous_scale="Tealgrn",
            )
            fig.update_layout(coloraxis_showscale=False)
            st.plotly_chart(fig, width="stretch")

        # Author association
        assoc = Counter(p.get("author_association", "UNKNOWN") for p in prs)
        col1, col2 = st.columns(2)
        with col1:
            fig = px.pie(
                names=list(assoc.keys()),
                values=list(assoc.values()),
                title="Author Type (Member vs Contributor vs External)",
                color_discrete_sequence=["#2dd4bf", "#6ee7b7", "#94a3b8"],
            )
            st.plotly_chart(fig, width="stretch")

        with col2:
            # SIG × kind heatmap
            sig_kind = defaultdict(lambda: defaultdict(int))
            for p in prs:
                sigs = [l for l in p.get("labels", []) if l.startswith("sig/")]
                kinds = [l for l in p.get("labels", []) if l.startswith("kind/")]
                for s in sigs:
                    for k in kinds:
                        sig_kind[s][k] += 1

            if sig_kind:
                top_sigs_list = [s for s, _ in Counter({s: sum(v.values()) for s, v in sig_kind.items()}).most_common(8)]
                top_kinds_list = [k for k, _ in Counter({k: sum(sig_kind[s].get(k, 0) for s in sig_kind) for k in set(k for s in sig_kind for k in sig_kind[s])}).most_common(5)]

                z = [[sig_kind[s].get(k, 0) for k in top_kinds_list] for s in top_sigs_list]
                fig = px.imshow(
                    z,
                    x=[k.replace("kind/", "") for k in top_kinds_list],
                    y=[s.replace("sig/", "") for s in top_sigs_list],
                    title="SIG × Kind Heatmap",
                    color_continuous_scale="Tealgrn",
                    labels={"color": "PRs"},
                )
                st.plotly_chart(fig, width="stretch")

        # Priority distribution table
        all_priorities = [
            "priority/critical-urgent",
            "priority/important-soon",
            "priority/important-longterm",
            "priority/backlog",
            "priority/awaiting-more-evidence",
        ]
        priority_counts = Counter()
        for p in prs:
            for l in p.get("labels", []):
                if l.startswith("priority/"):
                    priority_counts[l] += 1
        st.subheader("Priority Label Distribution")
        priority_table = []
        for pri in all_priorities:
            count = priority_counts.get(pri, 0)
            pct = count / len(prs) * 100 if prs else 0
            priority_table.append({
                "Priority": pri.replace("priority/", ""),
                "PRs": count,
                "%": f"{pct:.1f}%",
            })
        st.dataframe(priority_table, hide_index=True)

        # SIG × Priority breakdown — 100% stacked bar chart
        st.subheader("Priority by SIG")
        sig_priority = defaultdict(lambda: Counter())
        for p in prs:
            sigs = [l for l in p.get("labels", []) if l.startswith("sig/")]
            pris = [l for l in p.get("labels", []) if l.startswith("priority/")]
            for s in sigs:
                for pri in pris:
                    sig_priority[s][pri.replace("priority/", "")] += 1
        if sig_priority:
            pri_levels = ["critical-urgent", "important-soon", "important-longterm", "backlog", "awaiting-more-evidence"]
            pri_colors = {
                "critical-urgent": "#7f1d1d",
                "important-soon": "#f97316",
                "important-longterm": "#fbbf24",
                "backlog": "#6ee7b7",
                "awaiting-more-evidence": "#94a3b8",
            }
            # Sort SIGs by total PRs descending, take top 12
            sorted_sigs = sorted(sig_priority.items(), key=lambda x: sum(x[1].values()), reverse=True)[:12]
            sig_names = [s.replace("sig/", "") for s, _ in sorted_sigs]

            fig = go.Figure()
            for pri in pri_levels:
                pcts = []
                for sig, counts in sorted_sigs:
                    total = sum(counts.values())
                    pcts.append(counts.get(pri, 0) / total * 100 if total > 0 else 0)
                fig.add_trace(go.Bar(
                    y=sig_names,
                    x=pcts,
                    name=pri,
                    orientation="h",
                    marker_color=pri_colors[pri],
                    hovertemplate="%{y}: %{x:.0f}% " + pri + "<extra></extra>",
                ))
            fig.update_layout(
                barmode="stack",
                xaxis=dict(title="% of PRs", ticksuffix="%", range=[0, 100]),
                yaxis=dict(autorange="reversed"),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                height=400,
            )
            st.plotly_chart(fig, width="stretch")

# =====================================================================
# TAB 2: QUALITY
# =====================================================================
with tab2:
    st.header("PR Review")
    st.caption("Review engagement, feedback depth, and process signals")

    if not prs:
        st.warning("No PRs match the current filters.")
    else:
        review = [p.get("review_comments", 0) for p in prs]
        general = [p.get("comments", 0) for p in prs]
        total_eng = [r + g for r, g in zip(review, general)]
        zero_review = sum(1 for r in review if r == 0)

        # PR Type Breakdown first — horizontal bar like Top 15 Contributors
        kind_counts = Counter()
        for p in prs:
            for l in p.get("labels", []):
                if l.startswith("kind/"):
                    kind_counts[l.replace("kind/", "")] += 1

        if kind_counts:
            top_kinds = kind_counts.most_common(15)
            fig = px.bar(
                x=[c for _, c in top_kinds][::-1],
                y=[k for k, _ in top_kinds][::-1],
                orientation="h",
                title="PR Type Breakdown (kind/ labels)",
                labels={"x": "PRs", "y": "Kind"},
                color=[c for _, c in top_kinds][::-1],
                color_continuous_scale="Tealgrn",
            )
            fig.update_layout(coloraxis_showscale=False)
            st.plotly_chart(fig, width="stretch")

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Median Review Comments", f"{statistics.median(review):.0f}")
        c2.metric("Avg Comments/PR", f"{statistics.mean(total_eng):.1f}")
        c3.metric("Zero-Review PRs", f"{zero_review} ({zero_review/len(prs)*100:.1f}%)")
        lgtm = sum(1 for p in prs if "lgtm" in p.get("labels", []))
        c4.metric("LGTM Rate", f"{lgtm/len(prs)*100:.1f}%")

        col1, col2 = st.columns(2)

        with col1:
            # Review depth by PR size — table
            size_buckets = {"0–100": [], "101–500": [], "500+": []}
            for p in prs:
                tc = p.get("total_changes", 0)
                rc = p.get("review_comments", 0)
                if 0 < tc <= 100:
                    size_buckets["0–100"].append(rc)
                elif 100 < tc <= 500:
                    size_buckets["101–500"].append(rc)
                elif tc > 500:
                    size_buckets["500+"].append(rc)

            st.subheader("Avg Review Comments by PR Size")
            review_table = []
            for name, vals in size_buckets.items():
                if vals:
                    review_table.append({
                        "PR Size (lines)": name,
                        "PRs": len(vals),
                        "Avg Comments": f"{statistics.mean(vals):.1f}",
                        "Median Comments": f"{statistics.median(vals):.0f}",
                        "Zero-Review %": f"{sum(1 for v in vals if v == 0) / len(vals) * 100:.0f}%",
                    })
            st.dataframe(review_table, hide_index=True)

        with col2:
            # Review comment distribution
            fig = px.histogram(
                x=review, nbins=50,
                title="Review Comments Distribution",
                labels={"x": "Review Comments per PR", "y": "Count"},
                color_discrete_sequence=["#2dd4bf"],
            )
            fig.update_layout(xaxis=dict(range=[0, min(200, max(review))]))
            st.plotly_chart(fig, width="stretch")

# =====================================================================
# TAB 3: VELOCITY
# =====================================================================
with tab3:
    st.header("Lead Time")
    st.caption("Lead time, throughput, and delivery cadence")

    if not prs:
        st.warning("No PRs match the current filters.")
    else:
        lead_hours = [p["lead_time_hours"] for p in prs
                      if p.get("lead_time_hours") and p["lead_time_hours"] > 0]
        lead_days = [h / 24 for h in lead_hours]

        if lead_days:
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Median Lead Time", f"{statistics.median(lead_days):.1f} days")
            c2.metric("P90 Lead Time", f"{sorted(lead_days)[int(len(lead_days)*0.9)]:.1f} days")
            same_day = sum(1 for d in lead_days if d < 1)
            c3.metric("Same-Day Merges", f"{same_day} ({same_day/len(lead_days)*100:.1f}%)")
            over_30 = sum(1 for d in lead_days if d >= 30)
            c4.metric("Over 30 Days", f"{over_30} ({over_30/len(lead_days)*100:.1f}%)")

            # ── Candlestick lead time chart ──
            lt_granularity = st.radio("Group by", ["Day", "Week", "Month"], index=1, horizontal=True, key="lt_granularity")

            # Build per-PR date and lead_time_days
            lt_data = []
            for p in prs:
                md = p.get("_merged_date")
                lt = p.get("lead_time_hours")
                if md and lt and lt > 0:
                    lt_data.append({"date": md, "month": p.get("_month", ""), "lt_days": lt / 24})

            if lt_data:
                # Group by selected granularity
                from datetime import datetime as _dt, timedelta as _td
                grouped = defaultdict(list)
                for row in lt_data:
                    if lt_granularity == "Day":
                        key = row["date"]
                    elif lt_granularity == "Week":
                        d = _dt.strptime(row["date"], "%Y-%m-%d")
                        week_start = d - _td(days=d.weekday())
                        key = week_start.strftime("%Y-%m-%d")
                    else:
                        key = row["month"]
                    grouped[key].append(row["lt_days"])

                keys_sorted = sorted(grouped.keys())
                # Compute stats per bucket
                opens, highs, lows, closes = [], [], [], []
                hover_texts = []
                for k in keys_sorted:
                    vals = sorted(grouped[k])
                    n = len(vals)
                    mn = min(vals)
                    mx = max(vals)
                    if n >= 4:
                        q = statistics.quantiles(vals, n=4)
                        q1, med, q3 = q[0], q[1], q[2]
                    elif n >= 2:
                        q1 = vals[0]
                        med = statistics.median(vals)
                        q3 = vals[-1]
                    else:
                        q1 = med = q3 = vals[0]
                    # Candlestick: open=Q1, close=Q3 (box), low=min, high=max (wicks)
                    opens.append(q1)
                    closes.append(q3)
                    lows.append(mn)
                    highs.append(mx)
                    hover_texts.append(
                        f"Min: {mn:.1f}d<br>Q1: {q1:.1f}d<br>Median: {med:.1f}d<br>"
                        f"Q3: {q3:.1f}d<br>Max: {mx:.1f}d<br>PRs: {n}"
                    )

                # Format x-axis labels
                if lt_granularity == "Month":
                    month_abbr_map = {"01": "Jan", "02": "Feb", "03": "Mar", "04": "Apr",
                                      "05": "May", "06": "Jun", "07": "Jul", "08": "Aug",
                                      "09": "Sep", "10": "Oct", "11": "Nov", "12": "Dec"}
                    x_labels = [month_abbr_map.get(k.split("-")[1], k) for k in keys_sorted]
                elif lt_granularity == "Week":
                    x_labels = [f"W{_dt.strptime(k, '%Y-%m-%d').isocalendar()[1]}" for k in keys_sorted]
                else:
                    x_labels = keys_sorted

                # Single box trace with all data for tight spacing
                all_x = []
                all_y = []
                for i, k in enumerate(keys_sorted):
                    vals = grouped[k]
                    all_x.extend([x_labels[i]] * len(vals))
                    all_y.extend(vals)

                # Compute medians and means per bucket
                medians = [statistics.median(grouped[k]) for k in keys_sorted]
                means = [statistics.mean(grouped[k]) for k in keys_sorted]

                fig = go.Figure()
                fig.add_trace(go.Box(
                    x=all_x,
                    y=all_y,
                    marker=dict(color="rgba(124, 58, 237, 0.3)", outliercolor="rgba(124, 58, 237, 0.5)", size=4),
                    line=dict(color="rgba(124, 58, 237, 0.6)", width=1.5),
                    fillcolor="rgba(124, 58, 237, 0.15)",
                    boxmean=False,
                    whiskerwidth=0.8,
                    showlegend=False,
                    hoverinfo="y+name",
                    boxpoints=False,
                ))
                # Median markers (blue) — one per box, no connecting line
                fig.add_trace(go.Scatter(
                    x=x_labels, y=medians,
                    mode="markers",
                    marker=dict(size=8, color="#3b82f6", symbol="line-ew-open", line=dict(width=2, color="#3b82f6")),
                    name="Median",
                ))
                # Mean markers (red) — one per box, no connecting line
                fig.add_trace(go.Scatter(
                    x=x_labels, y=means,
                    mode="markers",
                    marker=dict(size=8, color="#ef4444", symbol="line-ew-open", line=dict(width=2, color="#ef4444")),
                    name="Mean",
                ))

                fig.update_layout(
                    title="Lead Time Distribution Over Time",
                    yaxis_title="Lead Time (days)",
                    xaxis=dict(tickmode="array", tickvals=x_labels, ticktext=x_labels),
                    legend=dict(x=0.01, y=0.99),
                    plot_bgcolor="rgba(0,0,0,0)",
                    paper_bgcolor="rgba(0,0,0,0)",
                )
                st.plotly_chart(fig, width="stretch")

            col1, col2 = st.columns(2)

            with col1:
                # Lead time distribution
                fig = px.histogram(
                    x=lead_days, nbins=60,
                    title="Lead Time Distribution (days)",
                    labels={"x": "Days (created → merged)", "y": "Count"},
                    color_discrete_sequence=["#f59e0b"],
                )
                fig.update_layout(xaxis=dict(range=[0, min(200, max(lead_days))]))
                fig.add_vline(x=statistics.median(lead_days), line_dash="dash",
                              line_color="#3b82f6", annotation_text="Median",
                              annotation=dict(font_color="#3b82f6"))
                fig.add_vline(x=statistics.mean(lead_days), line_dash="dot",
                              line_color="#ef4444", annotation_text="Mean",
                              annotation=dict(font_color="#ef4444"))
                st.plotly_chart(fig, width="stretch")

            with col2:
                # Lead time buckets — table
                buckets = {
                    "< 1 day": sum(1 for d in lead_days if d < 1),
                    "1–7 days": sum(1 for d in lead_days if 1 <= d < 7),
                    "7–30 days": sum(1 for d in lead_days if 7 <= d < 30),
                    "30–90 days": sum(1 for d in lead_days if 30 <= d < 90),
                    "> 90 days": sum(1 for d in lead_days if d >= 90),
                }
                st.subheader("Lead Time Buckets")
                bucket_table = []
                for name, count in buckets.items():
                    pct = count / len(lead_days) * 100 if lead_days else 0
                    bucket_table.append({
                        "Bucket": name,
                        "PRs": count,
                        "%": f"{pct:.1f}%",
                    })
                st.dataframe(bucket_table, hide_index=True)


# =====================================================================
# TAB 4: ALIGNMENT
# =====================================================================
with tab4:
    st.header("Alignment + AI Impact")

    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown("### :grey_question: Alignment")
        st.markdown("*Is engineering effort connected to business goals?*")
        st.caption("Cannot measure from GitHub API alone.\nRequires mapping commits to strategic priorities.")

    with col_b:
        st.markdown("### :violet[❓] AI Impact")
        st.markdown("*Is AI accelerating delivery or just increasing volume?*")
        st.caption("Cannot measure without before-and-after baselines.\nRequires tracking which commits used AI tools.")

    st.divider()

    st.warning(
        "**Standard quantitative measures _do not_ answer these questions. "
        "They are just the backbone.\n"
        "Business alignment is the dimension that matters most.**"
    )

    st.markdown(
        "**:orange[Alignment]** requires mapping code changes to business priorities. "
        "Are engineers building what the roadmap says matters? Or is effort scattered across "
        "unrelated work? This needs context no API provides."
    )

    st.markdown(
        "**:violet[AI Impact]** requires before-and-after baselines. "
        "Every company adopted Copilot. But without tracking which commits used AI "
        "and measuring quality/speed differences, leaders can't separate real gains from noise."
    )

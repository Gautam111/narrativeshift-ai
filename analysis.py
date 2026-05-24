"""
Run Analysis page — fetches Reddit posts and scores them with OpenAI.
Works in DEMO MODE if no API keys are set (uses realistic sample data).
"""
import streamlit as st
import time
from datetime import datetime
from utils.reddit_fetcher import fetch_reddit_posts
from utils.ai_scorer import score_narratives, DEMO_MODE

def render_analysis():
    st.markdown("""
    <div style="font-family:'Syne',sans-serif;font-size:1.6rem;font-weight:800;color:#F1F5F9;margin-bottom:0.3rem;">
        Run Narrative Analysis
    </div>
    <p style="color:#64748B;font-size:0.82rem;margin-bottom:1.5rem;font-family:'DM Mono',monospace;">
        Scan social platforms · Score brand risk with AI · Detect narrative shifts early
    </p>
    """, unsafe_allow_html=True)

    if DEMO_MODE:
        st.markdown("""
        <div style="background:rgba(59,130,246,0.08);border:1px solid rgba(59,130,246,0.3);
             border-left:4px solid #3B82F6;border-radius:8px;padding:0.8rem 1rem;margin-bottom:1rem;">
            <span style="font-family:'DM Mono',monospace;font-size:0.75rem;color:#60A5FA;">
            ℹ️ DEMO MODE — No API keys detected. Running with realistic sample data.<br>
            Add your OPENAI_API_KEY and REDDIT_CLIENT_ID to .env to enable live scanning.
            </span>
        </div>
        """, unsafe_allow_html=True)

    # ── Config panel ──────────────────────────────────────────────────────────
    with st.expander("⚙️ Scan Configuration", expanded=True):
        col1, col2, col3 = st.columns(3)
        with col1:
            brand_name = st.text_input("Brand / Company Name", value="Nike",
                                       placeholder="e.g. Nike, Nestlé, Samsung")
            subreddits  = st.text_input("Subreddits to scan",
                                        value="marketing,business,news,investing",
                                        help="Comma-separated subreddit names (no r/)")
        with col2:
            risk_threshold = st.slider("Alert threshold (risk score)", 1, 10, 7,
                                       help="Narratives scoring above this will be flagged as High/Critical")
            post_limit = st.slider("Posts to analyse per subreddit", 10, 100, 25)
        with col3:
            timeframe = st.selectbox("Timeframe", ["Last 4 hours","Last 8 hours","Last 24 hours","Last 7 days"],
                                     index=0)
            include_bluesky = st.checkbox("Include BlueSky scan (demo)", value=True)

    run_col, _ = st.columns([1,3])
    with run_col:
        run_btn = st.button("🛰️  Run NarrativeShift Scan")

    if run_btn:
        if not brand_name.strip():
            st.warning("Please enter a brand name.")
            return

        # ── Progress UI ───────────────────────────────────────────────────────
        progress_bar = st.progress(0)
        status_box   = st.empty()

        steps = [
            (15,  "🔗  Connecting to Reddit API..."),
            (35,  f"📡  Fetching posts mentioning '{brand_name}' across {len(subreddits.split(','))} subreddits..."),
            (55,  "🧠  Sending narratives to GPT-4o for risk scoring..."),
            (75,  "📊  Detecting velocity patterns and narrative clusters..."),
            (90,  "🗃️  Storing results in session memory..."),
            (100, "✅  Scan complete."),
        ]
        for pct, msg in steps:
            status_box.markdown(
                f"<p style='font-family:DM Mono,monospace;font-size:0.78rem;color:#3B82F6;'>{msg}</p>",
                unsafe_allow_html=True)
            progress_bar.progress(pct)
            time.sleep(0.6)

        status_box.empty()

        # ── Fetch + score ─────────────────────────────────────────────────────
        subs   = [s.strip() for s in subreddits.split(",") if s.strip()]
        posts  = fetch_reddit_posts(brand_name, subs, post_limit, timeframe)
        results = score_narratives(posts, brand_name, risk_threshold)

        # ── Store in session ──────────────────────────────────────────────────
        if "scan_history" not in st.session_state:
            st.session_state.scan_history = []
        st.session_state.scan_history.append({
            "timestamp": datetime.now().isoformat(),
            "brand": brand_name,
            "results": results,
        })
        st.session_state.latest_results = results
        st.session_state.latest_brand   = brand_name

        _render_results(results, brand_name, risk_threshold)

    elif "latest_results" in st.session_state:
        st.markdown("<p style='color:#64748B;font-size:0.8rem;font-family:DM Mono,monospace;'>Showing last scan results.</p>",
                    unsafe_allow_html=True)
        _render_results(st.session_state.latest_results,
                        st.session_state.latest_brand, 7)


def _render_results(results, brand_name, threshold):
    """Display scored narratives."""
    critical = [r for r in results if r["score"] >= 8]
    high     = [r for r in results if 6 <= r["score"] < 8]
    medium   = [r for r in results if 4 <= r["score"] < 6]
    low      = [r for r in results if r["score"] < 4]

    st.markdown(f"""
    <div class='section-header'>📋 Scan Results — {brand_name}</div>
    """, unsafe_allow_html=True)

    # Summary row
    s1, s2, s3, s4 = st.columns(4)
    summary_data = [
        ("CRITICAL", len(critical), "#EF4444"),
        ("HIGH",     len(high),     "#F97316"),
        ("MEDIUM",   len(medium),   "#EAB308"),
        ("LOW",      len(low),      "#22C55E"),
    ]
    for col, (label, count, color) in zip([s1,s2,s3,s4], summary_data):
        with col:
            st.markdown(f"""
            <div class="metric-card" style="text-align:center;">
                <div class="metric-label">{label}</div>
                <div class="metric-value" style="color:{color};font-size:2.4rem;">{count}</div>
            </div>
            """, unsafe_allow_html=True)

    # Detail tabs
    tab_names = [f"🔴 Critical ({len(critical)})", f"🟠 High ({len(high)})",
                 f"🟡 Medium ({len(medium)})", f"🟢 Low ({len(low)})"]
    tabs = st.tabs(tab_names)

    level_map = {"critical": critical, "high": high, "medium": medium, "low": low}
    for tab, (level, items) in zip(tabs, level_map.items()):
        with tab:
            if not items:
                st.markdown(f"<p style='color:#64748B;font-size:0.82rem;'>No {level} narratives detected.</p>",
                            unsafe_allow_html=True)
            for item in items:
                score_color = {"critical":"#EF4444","high":"#F97316","medium":"#EAB308","low":"#22C55E"}[level]
                themes_html = " ".join([f'<span class="chip chip-gray">{t}</span>' for t in item.get("themes",[])])
                st.markdown(f"""
                <div class="alert-{level}" style="margin:0.6rem 0;">
                    <div style="display:flex;justify-content:space-between;align-items:flex-start;">
                        <div class="alert-title">{item['title']}</div>
                        <div style="font-family:'DM Mono',monospace;font-size:1rem;font-weight:700;color:{score_color};">
                            {item['score']:.1f}<span style="font-size:0.6rem;color:#64748B;"> /10</span>
                        </div>
                    </div>
                    <div class="alert-meta">
                        📍 {item.get('source','Reddit')} &nbsp;·&nbsp;
                        ⏱ {item.get('time_ago','recently')} &nbsp;·&nbsp;
                        💬 {item.get('comments', 0)} comments &nbsp;·&nbsp;
                        ⬆️ {item.get('upvotes', 0)} upvotes
                    </div>
                    <div class="alert-summary">{item.get('ai_summary','')}</div>
                    <div class="alert-summary" style="margin-top:6px;">
                        <strong style="color:#94A3B8;">Recommended action:</strong>
                        {item.get('recommended_action','')}
                    </div>
                    <div style="margin-top:8px;">{themes_html}</div>
                </div>
                """, unsafe_allow_html=True)

    # Export
    st.markdown("<div class='section-header'>📥 Export</div>", unsafe_allow_html=True)
    import json, pandas as pd
    df = pd.DataFrame(results)[["title","score","source","time_ago","ai_summary","recommended_action"]]
    csv = df.to_csv(index=False).encode()
    ec1, ec2, _ = st.columns([1,1,3])
    with ec1:
        st.download_button("⬇️ Download CSV", data=csv,
                           file_name=f"narrativeshift_{brand_name}_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                           mime="text/csv")
    with ec2:
        st.download_button("⬇️ Download JSON",
                           data=json.dumps(results, indent=2).encode(),
                           file_name=f"narrativeshift_{brand_name}_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
                           mime="application/json")

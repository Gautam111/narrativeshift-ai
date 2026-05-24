"""Dashboard — live brand risk overview."""
import streamlit as st
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random

def render_dashboard():
    st.markdown(f"""
    <div style="display:flex;align-items:baseline;gap:12px;margin-bottom:0.3rem;">
        <span style="font-family:'Syne',sans-serif;font-size:1.6rem;font-weight:800;color:#F1F5F9;">
            Brand Narrative Monitor
        </span>
        <span style="font-family:'DM Mono',monospace;font-size:0.68rem;color:#22D3EE;
              background:rgba(34,211,238,0.1);padding:2px 10px;border-radius:20px;border:1px solid rgba(34,211,238,0.3);">
            LIVE
        </span>
    </div>
    <p style="color:#64748B;font-size:0.82rem;margin-bottom:1.5rem;font-family:'DM Mono',monospace;">
        Last scan: {datetime.now().strftime("%d %b %Y · %H:%M")} UTC &nbsp;|&nbsp; 4-hour rolling window
    </p>
    """, unsafe_allow_html=True)

    # ── Metrics ───────────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    metrics = [
        ("NARRATIVES TRACKED", "247", "↑ 18 since last scan", "#3B82F6"),
        ("CRITICAL ALERTS",    "3",   "↑ 2 new · last 4 hrs", "#EF4444"),
        ("AVG RISK SCORE",    "6.4 / 10", "↑ 1.2 vs yesterday", "#F97316"),
        ("ANALYST TIME SAVED", "~4.2 hrs", "This week", "#22C55E"),
    ]
    for col, (label, val, delta, color) in zip([c1, c2, c3, c4], metrics):
        with col:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">{label}</div>
                <div class="metric-value" style="color:{color};">{val}</div>
                <div class="metric-delta">{delta}</div>
            </div>
            """, unsafe_allow_html=True)

    # ── Alerts ────────────────────────────────────────────────────────────────
    st.markdown("<div class='section-header'>🚨 Active Narrative Alerts</div>", unsafe_allow_html=True)

    alerts = [
        dict(level="critical", title="Supply chain quality narrative gaining velocity",
             platform="Reddit · r/nutrition", time="38 min ago", score=9.1,
             volume="↑ 340% in 2 hrs",
             summary="Multiple threads converging around ingredient sourcing concerns. Sentiment shifted from isolated complaints to organised discussion. High cross-posting velocity detected across 4 subreddits.",
             themes=["quality","sourcing","supply-chain","recall-risk"]),
        dict(level="high", title="Executive leadership criticism amplifying",
             platform="Reddit · r/investing", time="1 hr 12 min ago", score=7.8,
             volume="↑ 180% in 4 hrs",
             summary="Criticism of a recent strategic decision picking up engagement from influential community members. Risk of spilling to financial media detected.",
             themes=["leadership","governance","PR-risk","financial-media"]),
        dict(level="medium", title="Competitor comparison narrative shifting",
             platform="BlueSky · multiple feeds", time="2 hrs 44 min ago", score=5.3,
             volume="↑ 90% in 4 hrs",
             summary="Users comparing product value proposition unfavourably to a new market entrant. Not yet crisis-level but shows early intent signals worth monitoring.",
             themes=["competitor","value-perception","switching-intent"]),
    ]

    score_colors = {"critical":"#EF4444","high":"#F97316","medium":"#EAB308","low":"#22C55E"}
    chip_classes  = {"critical":"chip-red","high":"chip-red","medium":"chip-yellow","low":"chip-green"}

    for a in alerts:
        lvl = a["level"]
        themes_html = " ".join([f'<span class="chip {chip_classes[lvl]}">{t}</span>' for t in a["themes"]])
        st.markdown(f"""
        <div class="alert-{lvl}">
            <div style="display:flex;justify-content:space-between;align-items:flex-start;">
                <div class="alert-title">{a['title']}</div>
                <div style="font-family:'DM Mono',monospace;font-size:1rem;font-weight:700;color:{score_colors[lvl]};">
                    {a['score']}<span style="font-size:0.6rem;color:#64748B;"> /10</span>
                </div>
            </div>
            <div class="alert-meta">📍 {a['platform']} &nbsp;·&nbsp; ⏱ {a['time']} &nbsp;·&nbsp; 📈 {a['volume']}</div>
            <div class="alert-summary">{a['summary']}</div>
            <div style="margin-top:8px;">{themes_html}</div>
        </div>
        """, unsafe_allow_html=True)

    # ── Charts ────────────────────────────────────────────────────────────────
    st.markdown("<div class='section-header'>📊 Narrative Trend Analysis</div>", unsafe_allow_html=True)
    ch1, ch2 = st.columns([3, 2])

    with ch1:
        now   = datetime.now()
        times = [now - timedelta(hours=x) for x in range(24, 0, -1)]
        risk  = [3.1,3.4,3.2,3.8,4.1,3.9,4.5,4.8,5.1,4.9,5.3,5.8,
                 6.1,5.9,6.4,7.1,7.8,7.2,7.9,8.4,9.1,8.8,9.1,9.3]
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=times, y=risk, fill='tozeroy',
            fillcolor='rgba(59,130,246,0.08)', line=dict(color='#3B82F6', width=2.5),
            hovertemplate='%{x|%H:%M}<br>Risk: %{y}<extra></extra>'))
        fig.add_hline(y=7.5, line_dash="dash", line_color="#EF4444", opacity=0.5,
                      annotation_text="Critical threshold", annotation_position="top right")
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            font=dict(family='DM Sans', color='#94A3B8', size=11),
            margin=dict(l=10,r=10,t=40,b=10), height=300,
            title=dict(text="Brand Risk Score — Last 24 Hours",
                       font=dict(size=13, color='#E2E8F0', family='Syne')),
            xaxis=dict(gridcolor='#1E2A45', tickformat='%H:%M'),
            yaxis=dict(gridcolor='#1E2A45', range=[0,10]),
        )
        st.plotly_chart(fig, use_container_width=True)

    with ch2:
        fig2 = go.Figure(go.Pie(
            labels=['Reddit','BlueSky','Other'], values=[61,29,10], hole=0.65,
            marker=dict(colors=['#3B82F6','#06B6D4','#1E3A5F'],
                        line=dict(color='#0A0E1A', width=3)),
            textfont=dict(family='DM Mono', size=10, color='#E2E8F0'),
        ))
        fig2.add_annotation(text="61%<br><span style='font-size:10px'>Reddit</span>",
                            x=0.5, y=0.5, showarrow=False,
                            font=dict(size=18, color='#3B82F6', family='Syne'))
        fig2.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            font=dict(family='DM Sans', color='#94A3B8'),
            margin=dict(l=10,r=10,t=40,b=10), height=300,
            title=dict(text="Source Distribution",
                       font=dict(size=13, color='#E2E8F0', family='Syne')),
            legend=dict(font=dict(color='#94A3B8', size=10, family='DM Mono'),
                        bgcolor='rgba(0,0,0,0)'),
        )
        st.plotly_chart(fig2, use_container_width=True)

    # ── Heatmap ───────────────────────────────────────────────────────────────
    st.markdown("<div class='section-header'>🌡️ Narrative Velocity Heatmap</div>", unsafe_allow_html=True)
    themes = ['quality-risk','leadership','competitor','pricing','crisis-signal','advocacy']
    hours  = [f"{h:02d}:00" for h in range(0,24,4)]
    random.seed(42)
    z = [[random.randint(1, 7) for _ in hours] for _ in themes]
    z[0][-1] = 9; z[0][-2] = 8  # spike

    fig3 = go.Figure(go.Heatmap(
        z=z, x=hours, y=themes,
        colorscale=[[0,'#0D1220'],[0.4,'#1D4ED8'],[0.7,'#F97316'],[1,'#EF4444']],
        hovertemplate='Theme: %{y}<br>Time: %{x}<br>Velocity: %{z}<extra></extra>',
        colorbar=dict(tickfont=dict(family='DM Mono',color='#94A3B8',size=9))
    ))
    fig3.update_layout(
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family='DM Sans', color='#94A3B8', size=11),
        margin=dict(l=10,r=10,t=10,b=10), height=250,
    )
    st.plotly_chart(fig3, use_container_width=True)

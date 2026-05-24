"""Narrative Log — history of all past scans."""
import streamlit as st
import pandas as pd
from datetime import datetime

_SAMPLE_LOG = [
    {"timestamp":"2026-05-24T06:00:00","brand":"Nike","total":38,"critical":2,"high":5,"avg_score":6.8},
    {"timestamp":"2026-05-24T02:00:00","brand":"Nike","total":31,"critical":0,"high":3,"avg_score":4.9},
    {"timestamp":"2026-05-23T22:00:00","brand":"Nike","total":29,"critical":1,"high":4,"avg_score":5.7},
    {"timestamp":"2026-05-23T18:00:00","brand":"Nike","total":44,"critical":3,"high":7,"avg_score":7.2},
    {"timestamp":"2026-05-23T14:00:00","brand":"Nike","total":27,"critical":0,"high":2,"avg_score":4.1},
]

def render_log():
    st.markdown("""
    <div style="font-family:'Syne',sans-serif;font-size:1.6rem;font-weight:800;color:#F1F5F9;margin-bottom:0.3rem;">
        Narrative Log
    </div>
    <p style="color:#64748B;font-size:0.82rem;margin-bottom:1.5rem;font-family:'DM Mono',monospace;">
        Full history of NarrativeShift scans and risk escalations
    </p>
    """, unsafe_allow_html=True)

    history = st.session_state.get("scan_history", [])
    log_data = []
    for h in history:
        results = h.get("results", [])
        critical = len([r for r in results if r["score"] >= 8])
        high     = len([r for r in results if 6 <= r["score"] < 8])
        avg_score = round(sum(r["score"] for r in results) / max(len(results),1), 1)
        log_data.append({
            "timestamp": h["timestamp"][:16].replace("T"," "),
            "brand": h["brand"],
            "total": len(results),
            "critical": critical,
            "high": high,
            "avg_score": avg_score,
        })

    # Merge with sample
    for s in _SAMPLE_LOG:
        log_data.append({
            "timestamp": s["timestamp"][:16].replace("T"," "),
            "brand": s["brand"],
            "total": s["total"],
            "critical": s["critical"],
            "high": s["high"],
            "avg_score": s["avg_score"],
        })

    df = pd.DataFrame(log_data)

    st.markdown("<div class='section-header'>📋 Scan History</div>", unsafe_allow_html=True)

    # Style the dataframe
    def color_score(val):
        if val >= 7: return "color: #EF4444"
        elif val >= 5: return "color: #F97316"
        elif val >= 3: return "color: #EAB308"
        return "color: #22C55E"

    styled = df.style.applymap(color_score, subset=["avg_score"])
    st.dataframe(styled, use_container_width=True, hide_index=True)

    st.markdown("<div class='section-header'>📈 Risk Score Trend Across Scans</div>", unsafe_allow_html=True)
    import plotly.graph_objects as go
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["timestamp"], y=df["avg_score"],
        mode="lines+markers",
        line=dict(color="#3B82F6", width=2),
        marker=dict(size=7, color="#06B6D4"),
    ))
    fig.add_hline(y=7, line_dash="dash", line_color="#EF4444", opacity=0.5)
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family='DM Sans', color='#94A3B8', size=11),
        margin=dict(l=10,r=10,t=10,b=10), height=280,
        xaxis=dict(gridcolor='#1E2A45'),
        yaxis=dict(gridcolor='#1E2A45', range=[0,10]),
    )
    st.plotly_chart(fig, use_container_width=True)

    if st.button("🗑️  Clear session history"):
        st.session_state.scan_history = []
        st.rerun()

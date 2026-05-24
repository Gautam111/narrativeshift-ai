"""
NarrativeShift AI — Predictive Brand Narrative Intelligence Engine
Main application entry point
"""

import streamlit as st

st.set_page_config(
    page_title="NarrativeShift AI",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded",
)

def load_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Syne:wght@600;700;800&family=DM+Sans:ital,wght@0,300;0,400;0,500;1,300&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
        background-color: #0A0E1A;
        color: #E2E8F0;
    }
    #MainMenu, footer, header { visibility: hidden; }
    .block-container { padding-top: 1.5rem; padding-bottom: 2rem; max-width: 1280px; }

    section[data-testid="stSidebar"] {
        background: #0D1220;
        border-right: 1px solid #1E2A45;
    }
    section[data-testid="stSidebar"] .stMarkdown p {
        color: #94A3B8; font-size: 0.78rem; font-family: 'DM Mono', monospace;
    }

    .ns-header { display:flex; align-items:center; gap:14px; padding:0 0 1.2rem 0; border-bottom:1px solid #1E2A45; margin-bottom:1.5rem; }
    .ns-logo { width:42px; height:42px; background:linear-gradient(135deg,#3B82F6 0%,#06B6D4 100%); border-radius:10px; display:flex; align-items:center; justify-content:center; font-size:1.4rem; }
    .ns-title { font-family:'Syne',sans-serif; font-size:1.5rem; font-weight:800; color:#F1F5F9; letter-spacing:-0.02em; line-height:1; }
    .ns-subtitle { font-family:'DM Mono',monospace; font-size:0.65rem; color:#3B82F6; letter-spacing:0.12em; text-transform:uppercase; margin-top:2px; }

    .metric-card { background:#0D1220; border:1px solid #1E2A45; border-radius:12px; padding:1.1rem 1.3rem; position:relative; overflow:hidden; }
    .metric-card::before { content:''; position:absolute; top:0; left:0; right:0; height:2px; background:linear-gradient(90deg,#3B82F6,#06B6D4); }
    .metric-label { font-family:'DM Mono',monospace; font-size:0.65rem; color:#64748B; text-transform:uppercase; letter-spacing:0.1em; margin-bottom:6px; }
    .metric-value { font-family:'Syne',sans-serif; font-size:2rem; font-weight:700; color:#F1F5F9; line-height:1; }
    .metric-delta { font-size:0.72rem; color:#22D3EE; margin-top:4px; font-family:'DM Mono',monospace; }

    .risk-critical { color:#EF4444; font-weight:600; }
    .risk-high { color:#F97316; font-weight:600; }
    .risk-medium { color:#EAB308; font-weight:600; }
    .risk-low { color:#22C55E; font-weight:600; }

    .alert-critical { background:rgba(239,68,68,0.08); border:1px solid rgba(239,68,68,0.35); border-left:4px solid #EF4444; border-radius:8px; padding:0.9rem 1.1rem; margin:0.5rem 0; }
    .alert-high { background:rgba(249,115,22,0.08); border:1px solid rgba(249,115,22,0.3); border-left:4px solid #F97316; border-radius:8px; padding:0.9rem 1.1rem; margin:0.5rem 0; }
    .alert-medium { background:rgba(234,179,8,0.07); border:1px solid rgba(234,179,8,0.3); border-left:4px solid #EAB308; border-radius:8px; padding:0.9rem 1.1rem; margin:0.5rem 0; }
    .alert-low { background:rgba(34,197,94,0.06); border:1px solid rgba(34,197,94,0.25); border-left:4px solid #22C55E; border-radius:8px; padding:0.9rem 1.1rem; margin:0.5rem 0; }
    .alert-title { font-family:'Syne',sans-serif; font-weight:700; font-size:0.88rem; color:#F1F5F9; margin-bottom:4px; }
    .alert-meta { font-family:'DM Mono',monospace; font-size:0.68rem; color:#64748B; }
    .alert-summary { font-size:0.82rem; color:#CBD5E1; margin-top:6px; line-height:1.5; }

    .section-header { font-family:'Syne',sans-serif; font-size:0.78rem; font-weight:700; color:#3B82F6; text-transform:uppercase; letter-spacing:0.12em; margin:1.5rem 0 0.8rem 0; display:flex; align-items:center; gap:8px; }
    .section-header::after { content:''; flex:1; height:1px; background:#1E2A45; }

    .chip { display:inline-block; padding:2px 10px; border-radius:20px; font-family:'DM Mono',monospace; font-size:0.65rem; margin:2px; }
    .chip-blue { background:rgba(59,130,246,0.15); color:#60A5FA; border:1px solid rgba(59,130,246,0.3); }
    .chip-red { background:rgba(239,68,68,0.12); color:#F87171; border:1px solid rgba(239,68,68,0.3); }
    .chip-yellow { background:rgba(234,179,8,0.12); color:#FDE047; border:1px solid rgba(234,179,8,0.3); }
    .chip-green { background:rgba(34,197,94,0.12); color:#4ADE80; border:1px solid rgba(34,197,94,0.3); }
    .chip-gray { background:rgba(100,116,139,0.15); color:#94A3B8; border:1px solid rgba(100,116,139,0.3); }

    .stButton > button { background:linear-gradient(135deg,#1D4ED8,#0E7490); color:white; border:none; border-radius:8px; font-family:'Syne',sans-serif; font-weight:700; font-size:0.82rem; padding:0.55rem 1.2rem; letter-spacing:0.04em; transition:opacity 0.2s; width:100%; }
    .stButton > button:hover { opacity:0.88; }

    .stTextInput > div > div > input, .stSelectbox > div > div { background:#0D1220 !important; border:1px solid #1E2A45 !important; color:#E2E8F0 !important; border-radius:8px !important; }

    .stTabs [data-baseweb="tab-list"] { background:transparent; border-bottom:1px solid #1E2A45; }
    .stTabs [data-baseweb="tab"] { font-family:'Syne',sans-serif; font-size:0.78rem; font-weight:700; color:#64748B; }
    .stTabs [aria-selected="true"] { color:#3B82F6 !important; border-bottom:2px solid #3B82F6 !important; background:transparent !important; }
    </style>
    """, unsafe_allow_html=True)


def sidebar_nav():
    with st.sidebar:
        st.markdown("""
        <div class="ns-header">
            <div class="ns-logo">🛰️</div>
            <div>
                <div class="ns-title">NarrativeShift</div>
                <div class="ns-subtitle">Brand Intelligence · AI</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        page = st.radio(
            "Navigation",
            ["🏠  Dashboard", "🔍  Run Analysis", "📋  Narrative Log", "⚙️  Settings"],
            label_visibility="collapsed"
        )

        st.markdown("---")
        st.markdown("<p>SCAN INTERVAL</p>", unsafe_allow_html=True)
        interval = st.select_slider(
            "Interval",
            options=["1 hr", "2 hr", "4 hr", "8 hr", "12 hr"],
            value="4 hr",
            label_visibility="collapsed"
        )
        st.markdown(f"<p style='font-family:DM Mono,monospace;font-size:0.68rem;color:#3B82F6;'>⏱ Next scan: ~{interval}</p>", unsafe_allow_html=True)
        st.markdown("---")
        st.markdown("<p>v1.0.0 · NarrativeShift AI<br>Built by Gautam Kalita</p>", unsafe_allow_html=True)

    return page


def main():
    load_css()
    page = sidebar_nav()

    if "Dashboard" in page:
        from pages.dashboard import render_dashboard
        render_dashboard()
    elif "Run Analysis" in page:
        from pages.analysis import render_analysis
        render_analysis()
    elif "Narrative Log" in page:
        from pages.log import render_log
        render_log()
    elif "Settings" in page:
        from pages.settings import render_settings
        render_settings()


if __name__ == "__main__":
    main()

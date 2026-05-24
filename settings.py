"""Settings page — API keys and configuration."""
import streamlit as st
import os

def render_settings():
    st.markdown("""
    <div style="font-family:'Syne',sans-serif;font-size:1.6rem;font-weight:800;color:#F1F5F9;margin-bottom:0.3rem;">
        Settings & Configuration
    </div>
    <p style="color:#64748B;font-size:0.82rem;margin-bottom:1.5rem;font-family:'DM Mono',monospace;">
        Connect your API keys to enable live scanning. All keys are stored locally in your .env file.
    </p>
    """, unsafe_allow_html=True)

    st.markdown("<div class='section-header'>🔑 API Credentials</div>", unsafe_allow_html=True)

    st.markdown("""
    <div style="background:rgba(59,130,246,0.08);border:1px solid rgba(59,130,246,0.3);
         border-radius:8px;padding:0.9rem 1.1rem;margin-bottom:1rem;">
        <span style="font-family:'DM Mono',monospace;font-size:0.75rem;color:#60A5FA;">
        ℹ️ Keys are never sent anywhere except directly to OpenAI / Reddit's own servers.
        Store them in a <strong>.env</strong> file at the project root (see README for instructions).
        </span>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**OpenAI**")
        openai_key = st.text_input("OPENAI_API_KEY",
                                   value=os.getenv("OPENAI_API_KEY",""),
                                   type="password",
                                   placeholder="sk-proj-...")
        st.caption("Used for GPT-4o narrative scoring and risk classification.")

        st.markdown("**Reddit**")
        reddit_id = st.text_input("REDDIT_CLIENT_ID",
                                   value=os.getenv("REDDIT_CLIENT_ID",""),
                                   placeholder="your-client-id")
        reddit_secret = st.text_input("REDDIT_CLIENT_SECRET",
                                      value=os.getenv("REDDIT_CLIENT_SECRET",""),
                                      type="password",
                                      placeholder="your-client-secret")
        st.caption("Create a free Reddit app at reddit.com/prefs/apps")

    with col2:
        st.markdown("**Qdrant Vector DB** *(optional — for narrative memory)*")
        qdrant_url = st.text_input("QDRANT_URL",
                                   value=os.getenv("QDRANT_URL",""),
                                   placeholder="https://your-cluster.qdrant.io")
        qdrant_key = st.text_input("QDRANT_API_KEY",
                                   value=os.getenv("QDRANT_API_KEY",""),
                                   type="password",
                                   placeholder="your-qdrant-api-key")
        st.caption("Free Qdrant Cloud cluster at cloud.qdrant.io — enables narrative memory across scans.")

        st.markdown("**Scan defaults**")
        default_brand = st.text_input("Default brand to monitor", value="")
        default_subs  = st.text_input("Default subreddits",
                                      value="marketing,business,news,investing")

    if st.button("💾  Save to .env"):
        lines = []
        if openai_key:   lines.append(f"OPENAI_API_KEY={openai_key}")
        if reddit_id:    lines.append(f"REDDIT_CLIENT_ID={reddit_id}")
        if reddit_secret:lines.append(f"REDDIT_CLIENT_SECRET={reddit_secret}")
        if qdrant_url:   lines.append(f"QDRANT_URL={qdrant_url}")
        if qdrant_key:   lines.append(f"QDRANT_API_KEY={qdrant_key}")
        if default_brand:lines.append(f"DEFAULT_BRAND={default_brand}")
        if default_subs: lines.append(f"DEFAULT_SUBREDDITS={default_subs}")
        try:
            with open(".env","w") as f:
                f.write("\n".join(lines))
            st.success("✅ Saved to .env — restart the app to apply.")
        except Exception as e:
            st.error(f"Could not write .env: {e}")

    st.markdown("<div class='section-header'>📖 Quick Start Guide</div>", unsafe_allow_html=True)
    st.markdown("""
    <div style="background:#0D1220;border:1px solid #1E2A45;border-radius:8px;padding:1rem 1.2rem;">
    <p style="font-family:'DM Mono',monospace;font-size:0.75rem;color:#94A3B8;line-height:1.8;">
    <span style="color:#3B82F6;">Step 1</span> — Get a free OpenAI API key at platform.openai.com<br>
    <span style="color:#3B82F6;">Step 2</span> — Create a Reddit app (free) at reddit.com/prefs/apps → "script" type<br>
    <span style="color:#3B82F6;">Step 3</span> — Paste keys above and click Save<br>
    <span style="color:#3B82F6;">Step 4</span> — Go to "Run Analysis", enter your brand name, and hit Scan<br>
    <span style="color:#22C55E;">✓ No OpenAI key?</span> The app runs in Demo Mode with realistic sample data — perfect for showcasing.
    </p>
    </div>
    """, unsafe_allow_html=True)

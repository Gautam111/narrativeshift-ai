
# 🛰️ NarrativeShift AI
### Predictive Brand Narrative Intelligence Engine

> *"Most listening tools tell you what happened. NarrativeShift tells you what's about to."*

<img width="1823" height="917" alt="Demo2" src="https://github.com/user-attachments/assets/fb323cbe-fbed-496a-87a2-e9a204ccef1b" />
<img width="742" height="882" alt="Demo1" src="https://github.com/user-attachments/assets/aa43f18c-0ae1-4c8e-a1a3-b595e1762f31" />
---

## What It Does

NarrativeShift AI monitors Reddit and BlueSky for any brand you specify, then uses GPT-4o to score each post for **narrative risk** — not just positive/negative sentiment, but the velocity, intent, and escalation potential of each conversation thread.

The system flags threatening narrative patterns **4–6 hours before** they reach mainstream media or trend on social platforms.

Built for brand managers, PR strategists, and consumer insights leaders who need to act on signals — not react to headlines.

---

## Key Features

| Feature | Description |
|---|---|
| 🔴 Risk Scoring | Every post scored 1–10 by GPT-4o using an analyst-grade prompt framework |
| 📡 Live Reddit Scanning | Pulls brand mentions across subreddits you specify via Reddit API |
| 🌡️ Velocity Heatmap | Visual view of narrative theme acceleration over time |
| 📋 Narrative Log | Full scan history with risk trend line |
| ⬇️ Export Ready | Download results as CSV or JSON |
| 🎭 Demo Mode | Fully functional without API keys — great for showcasing |

---

## Architecture

```
Social Platforms
  ├── Reddit API (PRAW)       ← real-time post fetching
  └── BlueSky (roadmap)

AI Scoring Layer (GPT-4o)
  ├── Risk score 1–10
  ├── Theme extraction
  ├── Analyst summary
  └── Recommended action

Vector Memory (Qdrant — optional)
  └── Narrative drift detection across weeks

Streamlit UI
  ├── Dashboard (live risk view)
  ├── Run Analysis (scan + results)
  ├── Narrative Log (history)
  └── Settings (API config)
```

---

## Quick Start

```bash
git clone https://github.com/gautam-kalita/narrativeshift-ai.git
cd narrativeshift-ai
pip install -r requirements.txt
cp .env.example .env   # add API keys (optional)
streamlit run app.py
```

Open http://localhost:8501 — the app works in Demo Mode without any keys.

---

## API Keys (Optional)

**OpenAI** → platform.openai.com → create API key → add as `OPENAI_API_KEY` in `.env`

**Reddit** → reddit.com/prefs/apps → Create App (script type) → copy Client ID + Secret → add to `.env`

**Qdrant** (optional) → cloud.qdrant.io → free cluster → add URL + key to `.env`

---

## Risk Score Framework

| Score | Level | Meaning | Action |
|---|---|---|---|
| 9–10 | 🔴 Critical | Active crisis; coordinated momentum | Escalate immediately |
| 7–8 | 🟠 High | Emerging threat; integrity risk | Prepare response assets |
| 5–6 | 🟡 Medium | Trust erosion signals | 48-hour watch |
| 3–4 | 🟢 Low | Isolated friction | Log and monitor |
| 1–2 | ⚪ Clear | Neutral or positive | No action |

---

## Built With

Streamlit · OpenAI API (GPT-4o) · PRAW (Reddit) · Plotly · Qdrant (optional)

---

## About

Built by **Gautam Kalita** — AI & Consumer Intelligence Strategist with 15 years in social listening and brand analytics. NarrativeShift AI was built to solve a recurring problem: by the time a listening platform flagged a crisis, the brand was already on the back foot. This tool is designed to flip that equation.

MIT License

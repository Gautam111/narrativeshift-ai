"""
AI narrative scorer.
Sends post text to GPT-4o with a structured prompt to:
  - Score brand risk 1–10
  - Identify narrative themes
  - Summarise the threat in analyst language
  - Suggest recommended action

Falls back to a deterministic demo scorer if no OPENAI_API_KEY is set.
"""
import os
import json
import re
import random
from datetime import datetime

try:
    from openai import OpenAI
    _OPENAI_AVAILABLE = True
except ImportError:
    _OPENAI_AVAILABLE = False

DEMO_MODE = not (bool(os.getenv("OPENAI_API_KEY")) and _OPENAI_AVAILABLE)

# ── System prompt ─────────────────────────────────────────────────────────────
_SYSTEM_PROMPT = """You are NarrativeShift AI — a senior brand intelligence analyst specialising in early detection of reputational threats and narrative shifts in social media data.

For each social media post provided, analyse it and return a JSON object with EXACTLY this structure:
{
  "score": <float 1.0–10.0>,
  "themes": [<list of 2–5 short theme tags>],
  "ai_summary": "<2–3 sentence analyst summary of the narrative risk>",
  "recommended_action": "<1 sentence specific action for the brand/comms team>"
}

Scoring guide:
9–10 = Active crisis signal; coordinated negative momentum; reputational emergency
7–8  = High risk; emerging negative narrative; executive or product integrity threat
5–6  = Medium risk; early dissatisfaction signals; competitive threat or trust erosion
3–4  = Low risk; isolated complaint; normal brand friction
1–2  = No risk; neutral or positive mention

Return ONLY the JSON object. No preamble, no markdown code fences."""


_SCORE_ACTIONS = {
    "critical": [
        "Escalate to PR leadership immediately; prepare holding statement within 2 hours.",
        "Activate crisis protocol; monitor for media pickup and suppress with owned content.",
        "Brief executive team; issue proactive statement before narrative reaches mainstream media.",
    ],
    "high": [
        "Flag for senior comms review; prepare response assets within 24 hours.",
        "Monitor velocity every 30 minutes; engage community manager to address top posts.",
        "Identify key amplifiers in thread; coordinate with legal before responding.",
    ],
    "medium": [
        "Add to weekly monitoring report; set velocity alert for 48-hour watch.",
        "Community manager to engage authentically in 3–5 highest-upvoted threads.",
        "Brief brand team; no public response yet but prepare holding message.",
    ],
    "low": [
        "Log and monitor; no immediate action required.",
        "Standard community engagement; no escalation needed.",
    ]
}

_THEME_POOLS = {
    "quality":      ["quality-risk","product-defect","standards","manufacturing"],
    "leadership":   ["leadership","governance","executive-risk","board"],
    "competitor":   ["competitive-threat","switching-intent","market-share","comparison"],
    "crisis":       ["crisis-signal","PR-risk","reputational-threat","viral-risk"],
    "sentiment":    ["negative-sentiment","trust-erosion","brand-fatigue","dissatisfaction"],
    "supply":       ["supply-chain","sourcing","transparency","operations"],
    "social":       ["social-velocity","amplification","influencer","community"],
    "financial":    ["financial-risk","earnings","investor-sentiment","analyst-concern"],
}

def _classify_level(score: float) -> str:
    if score >= 8:  return "critical"
    if score >= 6:  return "high"
    if score >= 4:  return "medium"
    return "low"


def _demo_score(post: dict, brand: str) -> dict:
    """Deterministic-ish scorer for demo mode — no API required."""
    text = (post["title"] + " " + post.get("text","")).lower()
    base_score = 3.0

    # Signal words
    boost_high   = ["crisis","controversy","recall","misleading","scandal","dangerous","lawsuit","broke","failed","worst","lying","fraud"]
    boost_medium = ["disappointing","worse","switching","competitor","concerned","worried","ignored","issue","problem","question"]
    boost_low    = ["interesting","wondering","question","curious","noticed","changed","different"]
    pos_words    = ["great","love","best","excellent","positive","impressed","recommend"]

    for w in boost_high:
        if w in text: base_score += 1.8
    for w in boost_medium:
        if w in text: base_score += 0.9
    for w in boost_low:
        if w in text: base_score += 0.4
    for w in pos_words:
        if w in text: base_score -= 0.8

    # Engagement signals
    upvotes  = post.get("upvotes", 0)
    comments = post.get("comments", 0)
    if upvotes  > 1000: base_score += 1.2
    elif upvotes > 300: base_score += 0.7
    if comments > 200:  base_score += 0.8
    elif comments > 50: base_score += 0.4

    # Jitter so scores aren't identical
    random.seed(hash(post["title"]))
    base_score += random.uniform(-0.3, 0.3)
    score = round(min(max(base_score, 1.0), 10.0), 1)
    level = _classify_level(score)

    # Pick themes
    theme_category = random.choice(list(_THEME_POOLS.keys()))
    themes = random.sample(_THEME_POOLS[theme_category], k=min(3, len(_THEME_POOLS[theme_category])))

    # Summary
    summaries = {
        "critical": f"This post exhibits strong crisis-level indicators for {brand}, with high engagement velocity suggesting coordinated negative momentum. The narrative touches on {themes[0].replace('-',' ')} — a theme historically linked to reputational escalation. Immediate monitoring and response preparation advised.",
        "high": f"An emerging {themes[0].replace('-',' ')} narrative around {brand} is gaining community traction. Upvote and comment volume indicate this is moving beyond isolated sentiment. Brand comms team should assess and prepare response assets within 24 hours.",
        "medium": f"Early signals of {themes[0].replace('-',' ')} dissatisfaction related to {brand} detected. Volume is moderate but the sentiment trajectory warrants a 48-hour watch window to assess whether this escalates.",
        "low": f"Low-risk mention of {brand} related to {themes[0].replace('-',' ')}. Standard community friction; no immediate action required. Log for trend analysis.",
    }
    action = random.choice(_SCORE_ACTIONS[level])

    return {
        **post,
        "score":              score,
        "themes":             themes,
        "ai_summary":         summaries[level],
        "recommended_action": action,
        "scored_by":          "demo",
    }


def _live_score(post: dict, brand: str, client) -> dict:
    """Score a single post using GPT-4o."""
    user_content = f"""Brand being monitored: {brand}

Post from {post.get('source','Reddit')}:
Title: {post['title']}
Body: {post.get('text','(no body text)')}
Upvotes: {post.get('upvotes',0)} | Comments: {post.get('comments',0)}
Posted: {post.get('time_ago','recently')}

Analyse this for brand narrative risk."""

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system",  "content": _SYSTEM_PROMPT},
                {"role": "user",    "content": user_content},
            ],
            temperature=0.2,
            max_tokens=300,
        )
        raw = response.choices[0].message.content.strip()
        # Strip markdown fences if model adds them
        raw = re.sub(r"^```[a-z]*\n?", "", raw)
        raw = re.sub(r"\n?```$", "", raw)
        parsed = json.loads(raw)
        return {
            **post,
            "score":              float(parsed.get("score", 5.0)),
            "themes":             parsed.get("themes", []),
            "ai_summary":         parsed.get("ai_summary", ""),
            "recommended_action": parsed.get("recommended_action", "Monitor and log."),
            "scored_by":          "gpt-4o",
        }
    except Exception:
        return _demo_score(post, brand)


def score_narratives(posts: list, brand: str, threshold: float = 7.0) -> list:
    """
    Score all posts. Returns list sorted by score descending.
    Uses GPT-4o when OPENAI_API_KEY is available, else demo scorer.
    """
    if not posts:
        return []

    if not DEMO_MODE:
        client  = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        scored  = [_live_score(p, brand, client) for p in posts]
    else:
        scored  = [_demo_score(p, brand) for p in posts]

    return sorted(scored, key=lambda x: x["score"], reverse=True)

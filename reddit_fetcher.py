"""
Reddit data fetcher.
Uses PRAW (Reddit API) when credentials are set; falls back to
realistic demo data so the app always works without API keys.
"""
import os
import random
from datetime import datetime, timedelta

try:
    import praw
    _PRAW_AVAILABLE = True
except ImportError:
    _PRAW_AVAILABLE = False

# ── Demo post templates ──────────────────────────────────────────────────────
_TEMPLATES = [
    "{brand} has completely changed their quality standards. I noticed it first 3 months ago but now it's undeniable. Multiple friends saying the same thing.",
    "Anyone else think {brand}'s new leadership direction is totally off-brand? They used to stand for something.",
    "Switching from {brand} to a competitor. Their customer service has become a joke and the community seems to agree.",
    "Interesting thread: {brand} quietly updated their terms of service. Some clauses in section 4 are concerning.",
    "{brand} response to the recent controversy was textbook damage control — didn't actually address anything.",
    "Long-time {brand} fan here. The last 3 releases have been disappointing. Is this a trend or a blip?",
    "PSA for {brand} users: there's a known issue with their latest batch that customer support won't acknowledge publicly.",
    "Why is {brand} ignoring the accessibility concerns people have been raising for months? Surprising for a company their size.",
    "Honest review after 6 months with {brand}: some good, some genuinely worrying. The community deserves transparency.",
    "{brand} just had a very rough earnings call. Some analysts are starting to ask the right questions.",
    "Just saw {brand} trending for the wrong reasons again. PR team must be having a rough week.",
    "Positive: {brand}'s new campaign is genuinely creative and earned. Nice to see them doing something right.",
    "I work adjacent to {brand}'s supply chain and what I'm hearing is not matching their public statements.",
    "Thread: collecting examples of {brand} misleading marketing claims. Already 47 responses in 2 hours.",
    "{brand} partnership announcement today — community reaction is... not what they expected.",
    "Does anyone actually believe {brand}'s sustainability report? The numbers don't add up.",
    "Competitor just launched a direct attack campaign against {brand}. The numbers they're citing are actually accurate.",
    "{brand} community mod just posted something unusual. Might be worth watching.",
    "Five years ago {brand} stood for quality. What happened? This community used to be so positive.",
    "Breaking: {brand} executive quietly left the company. No official statement yet.",
]

_SUBREDDITS_POOL = [
    "r/news", "r/marketing", "r/business", "r/investing",
    "r/technology", "r/AskReddit", "r/worldnews", "r/nutrition",
    "r/personalfinance", "r/entrepreneur",
]

def _time_ago_str(dt: datetime) -> str:
    delta = datetime.now() - dt
    mins  = int(delta.total_seconds() / 60)
    if mins < 60:    return f"{mins} min ago"
    if mins < 1440:  return f"{mins // 60} hr {mins % 60} min ago"
    return f"{mins // 1440} days ago"


def _make_demo_post(brand: str, idx: int, timeframe: str) -> dict:
    random.seed(idx * 7 + len(brand))
    hours_back = {"Last 4 hours": 4, "Last 8 hours": 8,
                  "Last 24 hours": 24, "Last 7 days": 168}.get(timeframe, 4)
    post_time = datetime.now() - timedelta(
        minutes=random.randint(1, hours_back * 60)
    )
    title = random.choice(_TEMPLATES).replace("{brand}", brand)
    return {
        "id":        f"demo_{idx:04d}",
        "title":     title,
        "text":      title + " " + random.choice([
            "Would love to hear others' experiences.",
            "Curious if this is isolated or widespread.",
            "Sharing for awareness.",
            "Has anyone escalated this officially?",
            "The response in the comments has been eye-opening.",
        ]),
        "source":    random.choice(_SUBREDDITS_POOL),
        "url":       f"https://reddit.com/r/example/comments/demo{idx}",
        "upvotes":   random.randint(12, 4800),
        "comments":  random.randint(3, 620),
        "created":   post_time.isoformat(),
        "time_ago":  _time_ago_str(post_time),
        "author":    f"u/user_{random.randint(1000,9999)}",
    }


def _fetch_demo(brand: str, subreddits: list, limit: int, timeframe: str) -> list:
    """Return realistic-looking demo posts."""
    count = min(limit * len(subreddits), 60)
    return [_make_demo_post(brand, i, timeframe) for i in range(count)]


def _fetch_live(brand: str, subreddits: list, limit: int, timeframe: str) -> list:
    """Fetch real Reddit posts via PRAW."""
    reddit = praw.Reddit(
        client_id     = os.getenv("REDDIT_CLIENT_ID"),
        client_secret = os.getenv("REDDIT_CLIENT_SECRET"),
        user_agent    = "NarrativeShiftAI/1.0 (by u/narrativeshift_bot)",
    )
    time_filter_map = {
        "Last 4 hours":  "day",   # PRAW doesn't support <1 day; filter post-fetch
        "Last 8 hours":  "day",
        "Last 24 hours": "day",
        "Last 7 days":   "week",
    }
    t_filter = time_filter_map.get(timeframe, "day")
    hours_back = {"Last 4 hours": 4, "Last 8 hours": 8,
                  "Last 24 hours": 24, "Last 7 days": 168}.get(timeframe, 4)
    cutoff = datetime.now() - timedelta(hours=hours_back)

    posts = []
    for sub in subreddits:
        try:
            subreddit = reddit.subreddit(sub)
            for post in subreddit.search(brand, sort="new", time_filter=t_filter, limit=limit):
                created = datetime.fromtimestamp(post.created_utc)
                if created < cutoff:
                    continue
                posts.append({
                    "id":       post.id,
                    "title":    post.title,
                    "text":     (post.selftext or "")[:500],
                    "source":   f"r/{sub}",
                    "url":      f"https://reddit.com{post.permalink}",
                    "upvotes":  post.score,
                    "comments": post.num_comments,
                    "created":  created.isoformat(),
                    "time_ago": _time_ago_str(created),
                    "author":   str(post.author),
                })
        except Exception:
            continue
    return posts


def fetch_reddit_posts(brand: str, subreddits: list, limit: int, timeframe: str) -> list:
    """
    Fetch posts mentioning `brand` from Reddit.
    Uses live API if credentials are set, otherwise returns demo data.
    """
    has_creds = bool(
        os.getenv("REDDIT_CLIENT_ID") and
        os.getenv("REDDIT_CLIENT_SECRET") and
        _PRAW_AVAILABLE
    )
    if has_creds:
        try:
            return _fetch_live(brand, subreddits, limit, timeframe)
        except Exception:
            pass   # fall through to demo on any error
    return _fetch_demo(brand, subreddits, limit, timeframe)

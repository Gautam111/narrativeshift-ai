"""
narrativeshift/scraper.py
Pulls social data from Reddit, BlueSky, or demo datasets.
In demo mode: returns pre-loaded realistic social posts.
With API keys: connects to live Reddit/BlueSky APIs.
"""

import random
from datetime import datetime, timedelta


# ─── Demo Data Bank ───────────────────────────────────────────────────────────
# Realistic social posts simulating an emerging PR narrative around a brand.
# These rotate to simulate different scan windows.

DEMO_POSTS_TEMPLATE = [
    # Negative / risk signals
    {
        "text": "Anyone else notice {brand}'s quality has gone downhill since last year? Bought their latest and it fell apart in 3 weeks. Never had this issue before. Is this a new supplier thing?",
        "subreddit": "r/{brand}",
        "score": 847,
        "comments": 234,
        "time": "2h ago",
        "sentiment": "negative",
        "intent": "complaint",
        "risk": "HIGH"
    },
    {
        "text": "My friend works at a warehouse that ships for {brand}. She says returns have shot up 40% this quarter. Something's going on with their manufacturing. Watch this space.",
        "subreddit": "r/consumeradvice",
        "score": 1203,
        "comments": 412,
        "time": "3h ago",
        "sentiment": "negative",
        "intent": "insider_claim",
        "risk": "CRITICAL"
    },
    {
        "text": "Three of my coworkers had issues with {brand} products this month. At first I thought it was bad luck, but now I'm wondering if it's systemic. Anyone else seeing this pattern?",
        "subreddit": "r/frugal",
        "score": 392,
        "comments": 88,
        "time": "4h ago",
        "sentiment": "negative",
        "intent": "pattern_signal",
        "risk": "HIGH"
    },
    {
        "text": "Not trying to be dramatic but {brand}'s customer service gave me the absolute runaround for 3 weeks on a defective product. Had to go to my bank for a chargeback. Their support has completely broken down.",
        "subreddit": "r/CustomerService",
        "score": 2140,
        "comments": 567,
        "time": "1h ago",
        "sentiment": "very_negative",
        "intent": "escalation",
        "risk": "CRITICAL"
    },
    {
        "text": "Influencer I follow just quietly deleted her {brand} partnership posts. No explanation. Hmm.",
        "subreddit": "r/Deinfluencing",
        "score": 5670,
        "comments": 891,
        "time": "5h ago",
        "sentiment": "suspicious",
        "intent": "reputation_signal",
        "risk": "CRITICAL"
    },
    # Medium signals
    {
        "text": "Heard {brand} is switching manufacturers but can't confirm. Anyone with supply chain knowledge know if this is real? Asking because I'm a long-term customer and considering alternatives.",
        "subreddit": "r/supplychain",
        "score": 234,
        "comments": 67,
        "time": "6h ago",
        "sentiment": "neutral_concern",
        "intent": "inquiry",
        "risk": "MEDIUM"
    },
    {
        "text": "The {brand} discourse is getting interesting on here. Quality complaints are up but their marketing spend is also up. Classic masking pattern? Or am I reading too much into it.",
        "subreddit": "r/marketing",
        "score": 445,
        "comments": 112,
        "time": "3h ago",
        "sentiment": "analytical",
        "intent": "meta_commentary",
        "risk": "MEDIUM"
    },
    # Low / positive
    {
        "text": "Still love {brand} despite the drama on here. Their core product line has been consistent for me for 5 years. Just avoid the newer stuff until they sort it out.",
        "subreddit": "r/{brand}",
        "score": 189,
        "comments": 34,
        "time": "7h ago",
        "sentiment": "positive",
        "intent": "defense",
        "risk": "LOW"
    },
    {
        "text": "Just got my {brand} order and it's perfect as always. Maybe I'm just lucky but haven't had any issues. Sample size of one, I know.",
        "subreddit": "r/BuyItForLife",
        "score": 67,
        "comments": 12,
        "time": "8h ago",
        "sentiment": "positive",
        "intent": "testimonial",
        "risk": "LOW"
    }
]


class SocialScraper:
    """
    Fetches social posts for a given brand from configured sources.
    
    In demo mode: returns pre-built realistic social data.
    With Reddit credentials: connects to Reddit's PRAW API.
    With BlueSky credentials: connects to ATProto API.
    """

    def __init__(self, brand: str, demo_mode: bool = True,
                 reddit_client_id: str = None, reddit_secret: str = None):
        self.brand = brand
        self.demo_mode = demo_mode
        self.reddit_client_id = reddit_client_id
        self.reddit_secret = reddit_secret

    def fetch(self) -> list:
        if self.demo_mode:
            return self._fetch_demo()
        
        posts = []
        
        try:
            posts.extend(self._fetch_reddit())
        except Exception as e:
            print(f"Reddit fetch failed: {e}. Falling back to demo data.")
            posts.extend(self._fetch_demo()[:5])
        
        return posts

    def _fetch_demo(self) -> list:
        """Returns templated demo posts with brand name injected."""
        posts = []
        for p in DEMO_POSTS_TEMPLATE:
            post = p.copy()
            post["text"] = p["text"].format(brand=self.brand)
            post["subreddit"] = p["subreddit"].format(brand=self.brand)
            posts.append(post)
        return posts

    def _fetch_reddit(self) -> list:
        """
        Live Reddit scraper using PRAW.
        Requires: reddit_client_id, reddit_client_secret in .env
        Searches for brand mentions across relevant subreddits.
        """
        try:
            import praw
            reddit = praw.Reddit(
                client_id=self.reddit_client_id,
                client_secret=self.reddit_secret,
                user_agent=f"NarrativeShiftAI:v1.0 (brand monitoring for {self.brand})"
            )
            
            posts = []
            subreddits_to_check = [
                self.brand.lower(),
                "all",
                "consumeradvice",
                "AskReddit"
            ]
            
            for sub_name in subreddits_to_check[:2]:  # Limit API calls
                try:
                    subreddit = reddit.subreddit(sub_name)
                    for post in subreddit.new(limit=25):
                        if self.brand.lower() in post.title.lower() or \
                           self.brand.lower() in (post.selftext or "").lower():
                            posts.append({
                                "text": post.title + " " + (post.selftext or "")[:200],
                                "subreddit": f"r/{sub_name}",
                                "score": post.score,
                                "comments": post.num_comments,
                                "time": self._format_time(post.created_utc),
                                "url": f"https://reddit.com{post.permalink}",
                                "sentiment": "unknown",
                                "intent": "unknown",
                                "risk": "PENDING"
                            })
                except Exception:
                    continue
            
            return posts

        except ImportError:
            print("PRAW not installed. Run: pip install praw")
            return self._fetch_demo()

    def _format_time(self, utc_timestamp: float) -> str:
        from datetime import timezone
        post_time = datetime.fromtimestamp(utc_timestamp, tz=timezone.utc)
        now = datetime.now(tz=timezone.utc)
        diff = now - post_time
        hours = int(diff.total_seconds() / 3600)
        if hours == 0:
            minutes = int(diff.total_seconds() / 60)
            return f"{minutes}m ago"
        return f"{hours}h ago"

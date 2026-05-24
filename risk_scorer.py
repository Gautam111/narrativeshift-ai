"""
narrativeshift/risk_scorer.py
Aggregates narrative clusters into a composite risk score and executive brief.
"""

from datetime import datetime


SENSITIVITY_WEIGHTS = {
    "Low":    {"CRITICAL": 35, "HIGH": 20, "MEDIUM": 8,  "LOW": 2},
    "Medium": {"CRITICAL": 40, "HIGH": 25, "MEDIUM": 10, "LOW": 3},
    "High":   {"CRITICAL": 45, "HIGH": 30, "MEDIUM": 12, "LOW": 4},
    "Max":    {"CRITICAL": 50, "HIGH": 35, "MEDIUM": 15, "LOW": 5},
}

BRIEF_TEMPLATES = {
    "critical": (
        "NarrativeShift has detected {critical_count} CRITICAL signal cluster(s) for {brand}. "
        "Emotional velocity is accelerating at {velocity} over the past 4 hours. "
        "The dominant narrative — '{top_theme}' — is estimated to reach mainstream visibility "
        "in approximately {trend_eta}. This is the pre-trend window where intervention is most effective. "
        "Immediate PR team activation and prepared response messaging are strongly recommended."
    ),
    "high": (
        "NarrativeShift has detected elevated risk signals for {brand}. "
        "While no single cluster has reached critical mass, the convergence of {cluster_count} "
        "risk clusters suggests building narrative pressure. The leading signal — '{top_theme}' — "
        "is gaining engagement velocity. Monitor closely over the next 4-hour cycle and "
        "prepare a holding statement for customer-facing teams."
    ),
    "stable": (
        "NarrativeShift's current scan shows {brand}'s brand narrative is broadly stable. "
        "Low-level complaint signals are present but within normal baseline ranges. "
        "No clustering or velocity patterns indicate imminent trending risk. "
        "Continue scheduled monitoring. Next scan in 4 hours."
    )
}

SAMPLE_POSTS_DEMO = [
    {
        "text": "Anyone else notice {brand}'s quality has gone downhill since last year? Bought their latest and it fell apart in 3 weeks.",
        "subreddit": "r/{brand}",
        "score": 847,
        "time": "2h ago",
        "intent": "complaint",
        "risk": "HIGH"
    },
    {
        "text": "My friend works at a warehouse that ships for {brand}. She says returns have shot up 40% this quarter. Something's going on.",
        "subreddit": "r/consumeradvice",
        "score": 1203,
        "time": "3h ago",
        "intent": "insider_claim",
        "risk": "CRITICAL"
    },
    {
        "text": "Influencer I follow just quietly deleted her {brand} partnership posts. No explanation. Hmm.",
        "subreddit": "r/Deinfluencing",
        "score": 5670,
        "time": "5h ago",
        "intent": "reputation_signal",
        "risk": "CRITICAL"
    },
    {
        "text": "{brand}'s customer service gave me the absolute runaround for 3 weeks. Had to go to my bank for a chargeback.",
        "subreddit": "r/CustomerService",
        "score": 2140,
        "time": "1h ago",
        "intent": "escalation",
        "risk": "CRITICAL"
    },
    {
        "text": "Still love {brand} despite the drama. Their core product line has been consistent for me for 5 years.",
        "subreddit": "r/{brand}",
        "score": 189,
        "time": "7h ago",
        "intent": "defense",
        "risk": "LOW"
    },
    {
        "text": "Three of my coworkers had issues with {brand} products this month. Starting to wonder if it's systemic.",
        "subreddit": "r/frugal",
        "score": 392,
        "time": "4h ago",
        "intent": "pattern_signal",
        "risk": "HIGH"
    },
]


class RiskScorer:
    """
    Computes composite brand risk score from narrative clusters.
    Generates executive brief and recommended actions.
    """

    def __init__(self, sensitivity: str = "High"):
        self.sensitivity = sensitivity
        self.weights = SENSITIVITY_WEIGHTS.get(sensitivity, SENSITIVITY_WEIGHTS["High"])

    def score(self, narratives: list) -> dict:
        if not narratives:
            return self._empty_report()

        # Composite score
        raw_score = 0
        critical_count = 0
        high_count = 0
        
        for n in narratives:
            level = n.get("risk_level", "LOW")
            weight = self.weights.get(level, 2)
            raw_score += weight
            if level == "CRITICAL":
                critical_count += 1
            elif level == "HIGH":
                high_count += 1

        overall_score = min(raw_score, 100)

        # Top narrative
        sorted_narratives = sorted(
            narratives,
            key=lambda x: ["LOW", "MEDIUM", "HIGH", "CRITICAL"].index(x.get("risk_level", "LOW")),
            reverse=True
        )
        top = sorted_narratives[0] if sorted_narratives else {}
        top_theme = top.get("theme", "Unknown")
        top_velocity = top.get("velocity", "→ stable")
        top_eta = top.get("trend_eta", "N/A")

        # Executive brief
        if critical_count > 0:
            brief = BRIEF_TEMPLATES["critical"].format(
                critical_count=critical_count,
                brand="the monitored brand",
                velocity=top_velocity,
                top_theme=top_theme,
                trend_eta=top_eta
            )
        elif high_count > 0:
            brief = BRIEF_TEMPLATES["high"].format(
                brand="the monitored brand",
                cluster_count=len(narratives),
                top_theme=top_theme
            )
        else:
            brief = BRIEF_TEMPLATES["stable"].format(brand="the monitored brand")

        # Recommended actions
        actions = self._generate_actions(narratives, critical_count, high_count)

        # Hours ahead metric
        hours_ahead = "4–6h" if overall_score >= 60 else "2–4h" if overall_score >= 30 else "< 2h"

        return {
            "overall_risk_score": overall_score,
            "critical_signals": critical_count,
            "shift_velocity": top_velocity,
            "hours_ahead": hours_ahead,
            "brief": brief,
            "actions": actions,
            "sample_posts": SAMPLE_POSTS_DEMO,  # In live mode these come from scraper
            "top_theme": top_theme,
            "scan_metadata": {
                "sensitivity": self.sensitivity,
                "narrative_clusters": len(narratives),
                "timestamp": datetime.now().isoformat()
            }
        }

    def _generate_actions(self, narratives: list, critical_count: int, high_count: int) -> list:
        actions = []
        
        themes = [n.get("theme", "") for n in narratives if n.get("risk_level") in ["CRITICAL", "HIGH"]]
        
        if critical_count > 0:
            actions.append(f"Alert PR and communications team — {critical_count} critical narrative(s) detected")
            actions.append("Prepare holding statement addressing: " + (themes[0] if themes else "emerging concern"))
        
        if high_count > 0 or critical_count > 0:
            actions.append("Brief social media and customer service teams on escalation watch")
        
        if any("influencer" in t.lower() or "partner" in t.lower() for t in themes):
            actions.append("Contact influencer partnerships team to review relationship status")
        
        if any("customer service" in t.lower() or "support" in t.lower() for t in themes):
            actions.append("Escalate customer service queue to senior support — chargeback signals detected")
        
        actions.append("Schedule next NarrativeShift scan in 4 hours to track velocity change")
        
        return actions[:5]

    def _empty_report(self) -> dict:
        return {
            "overall_risk_score": 0,
            "critical_signals": 0,
            "shift_velocity": "→ stable",
            "hours_ahead": "N/A",
            "brief": "No narrative clusters detected. Brand appears stable.",
            "actions": ["Continue scheduled monitoring."],
            "sample_posts": []
        }

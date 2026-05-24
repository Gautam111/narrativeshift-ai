"""
narrativeshift/analyzer.py
Core NLP engine. Groups posts into narrative clusters using LLM analysis.
In demo mode: returns pre-built realistic narrative clusters.
With OpenAI key: sends posts to GPT-4o for live analysis.
"""

import json
import re


# ─── Demo Narrative Clusters ──────────────────────────────────────────────────
# Simulated output of what the LLM would detect from the social posts.
# These mirror realistic PR crisis scenarios from the author's practitioner work.

DEMO_NARRATIVES_TEMPLATE = [
    {
        "theme": "Product Quality Deterioration",
        "risk_level": "CRITICAL",
        "source": "Reddit · 5 threads",
        "summary": (
            "A coordinated cluster of complaints across r/{{brand}}, r/frugal, and r/consumeradvice "
            "is showing early signs of a product quality narrative. Users are drawing comparisons to "
            "previous versions and speculating about supplier changes. Emotional language is accelerating "
            "with terms like 'never buying again' and 'systemic issue' appearing in high-engagement threads. "
            "This cluster has moved from isolated anecdotes to pattern-recognition commentary — "
            "a key inflection point that precedes mainstream media pickup."
        ),
        "signals": ["quality_drop", "supplier_speculation", "repeat_purchase_loss", "pattern_language"],
        "post_count": 47,
        "velocity": "↑ +84% / 4h",
        "trend_eta": "~5 hours"
    },
    {
        "theme": "Influencer Relationship Fracture",
        "risk_level": "CRITICAL",
        "source": "Reddit · 2 threads",
        "summary": (
            "A high-signal observation on r/Deinfluencing has noted a prominent influencer silently "
            "removing {{brand}} partnership content without public explanation. This is a weak but "
            "consequential signal — influencer exits often precede or coincide with negative brand "
            "information becoming public. The thread has gained significant traction within 5 hours, "
            "suggesting audience awareness is building. NDA expiry or crisis anticipation are "
            "common drivers. Recommend monitoring the influencer's account directly."
        ),
        "signals": ["influencer_exit", "partnership_dissolution", "reputation_anticipation", "speculative_amplification"],
        "post_count": 12,
        "velocity": "↑ +210% / 4h",
        "trend_eta": "~3 hours"
    },
    {
        "theme": "Customer Service Breakdown Narrative",
        "risk_level": "HIGH",
        "source": "Reddit · 3 threads",
        "summary": (
            "Multiple users on r/CustomerService are amplifying a thread about {{brand}}'s support "
            "responsiveness, with several reporting escalating to chargebacks. This is a secondary "
            "narrative that compounds quality complaints — when consumers feel unsupported after a "
            "bad product experience, the emotional intensity of their public posts increases sharply. "
            "This narrative will likely merge with the quality cluster within 6–8 hours if not addressed."
        ),
        "signals": ["chargeback_language", "support_failure", "emotional_escalation", "secondary_amplification"],
        "post_count": 29,
        "velocity": "↑ +56% / 4h",
        "trend_eta": "~7 hours"
    },
    {
        "theme": "Positive Brand Defense (Counter-Narrative)",
        "risk_level": "LOW",
        "source": "Reddit · 4 threads",
        "summary": (
            "A subset of long-term customers are actively defending {{brand}} in the same threads "
            "where complaints are appearing. This is a normal community response pattern. The volume "
            "of positive defense posts is currently insufficient to suppress the negative narrative "
            "velocity, but signals an active brand community that could be engaged through community "
            "management to organically stabilize sentiment."
        ),
        "signals": ["brand_defense", "loyal_segment", "counter_narrative", "community_signal"],
        "post_count": 18,
        "velocity": "→ stable",
        "trend_eta": "N/A"
    }
]


ANALYSIS_PROMPT = """
You are an expert brand intelligence analyst with 15 years of experience in social listening and PR crisis detection.

Analyze the following social media posts about {brand}. Group them into narrative clusters and return structured JSON.

For each cluster, identify:
- theme: The core narrative (be specific, not generic)
- risk_level: CRITICAL / HIGH / MEDIUM / LOW
- source: Where the conversation is happening
- summary: A 3-4 sentence analyst-grade summary explaining WHY this is a risk, what signals indicate momentum, and what the likely trajectory is
- signals: 3-5 specific signal tags that characterize this cluster (e.g., "supplier_speculation", "influencer_exit")
- post_count: Estimated number of posts in this cluster
- velocity: Trend direction as a string (e.g., "↑ +84% / 4h")
- trend_eta: Estimated time until mainstream visibility (e.g., "~5 hours" or "N/A")

Social Posts:
{posts}

Return ONLY a JSON array of narrative clusters. No other text. No markdown.
"""


class NarrativeAnalyzer:
    """
    Uses LLM to group social posts into narrative clusters with risk signals.
    """

    def __init__(self, api_key: str = None, demo_mode: bool = True):
        self.api_key = api_key
        self.demo_mode = demo_mode

    def analyze(self, posts: list, brand: str) -> list:
        if self.demo_mode or not self.api_key:
            return self._demo_narratives(brand)
        
        try:
            return self._live_analysis(posts, brand)
        except Exception as e:
            print(f"Live analysis failed: {e}. Returning demo narratives.")
            return self._demo_narratives(brand)

    def _demo_narratives(self, brand: str) -> list:
        """Returns pre-built analyst-quality narrative clusters."""
        narratives = []
        for n in DEMO_NARRATIVES_TEMPLATE:
            narrative = n.copy()
            narrative["summary"] = n["summary"].replace("{{brand}}", brand)
            narratives.append(narrative)
        return narratives

    def _live_analysis(self, posts: list, brand: str) -> list:
        """Sends posts to OpenAI GPT-4o for live narrative clustering."""
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.api_key)
            
            posts_text = "\n\n".join([
                f"[{i+1}] Source: {p.get('subreddit', 'unknown')} | Score: {p.get('score', 0)}\n{p.get('text', '')}"
                for i, p in enumerate(posts[:20])  # Limit to 20 posts per call
            ])
            
            prompt = ANALYSIS_PROMPT.format(brand=brand, posts=posts_text)
            
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a senior PR and brand intelligence analyst. You detect emerging narrative threats from social data before they trend. Be specific, analytical, and direct. Return only valid JSON."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,  # Low temp for consistent structured output
                max_tokens=2000
            )
            
            raw = response.choices[0].message.content.strip()
            # Strip markdown code fences if model adds them
            raw = re.sub(r"```json|```", "", raw).strip()
            
            narratives = json.loads(raw)
            return narratives
            
        except ImportError:
            raise RuntimeError("openai package not installed. Run: pip install openai")
        except json.JSONDecodeError as e:
            raise RuntimeError(f"LLM returned invalid JSON: {e}")

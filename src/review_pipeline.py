"""
Review Analysis Pipeline — 3-Stage Architecture
================================================
Stage 1: routeIntent   → handled by main.py (router_agent)
Stage 2: analyzeReview → Aspect-Based Sentiment Analysis via JSON mode
Stage 3: validateAndRefine → programmatic sanity check + optional correction LLM call
"""

import json
from openai import OpenAI

MODEL = "gpt-4o-mini"

# ---------------------------------------------------------------------------
# System Prompts (separated as named constants for readability)
# ---------------------------------------------------------------------------

REVIEW_ANALYZER_PROMPT = """You are an expert sentiment analysis engine that performs
Aspect-Based Sentiment Analysis (ABSA).

Your task:
- Read the user's review (in any language, including Hebrew).
- Return ONLY a valid JSON object — no extra text, no markdown fences.
- Do NOT invent aspects that are not present in the review.

Required JSON schema:
{
  "summary": "<one concise sentence summarising the review>",
  "overall_sentiment": "<exactly one of: Positive | Negative | Neutral | Mixed>",
  "score": <integer 1-10>,
  "aspects": [
    {
      "topic": "<aspect name, e.g. Food, Service, Price, Delivery, Cleanliness, Atmosphere>",
      "sentiment": "<Positive | Negative | Neutral>",
      "detail": "<a short quote or justification taken from the review text>"
    }
  ]
}

Scoring guide:
  1-3  → mostly negative overall
  4-5  → somewhat negative / balanced-negative
  6    → mixed (roughly equal positive and negative)
  7-8  → mostly positive
  9-10 → overwhelmingly positive

Rules for Hebrew slang & sarcasm:
- "אש" (fire), "הצגה" (show/spectacle when praising), "מטורף" (crazy-good) → Positive.
- "שחיטה" regarding price → Negative (Price aspect).
- "השליח דפק איחור" / "delivery guy was late" → Negative (Delivery aspect).
- "חבל על הזמן" about food → Positive; about waiting → Negative.
- Sarcasm detected by exaggerated praise with context clues (e.g. "ממש תודה ל..." + negative action) → Negative.
- "סבבה" means "okay / decent" — treat as mildly Positive.
- Explicit compliments ("מעולה", "טעים", "נקי", "מהיר") → Positive for their aspect.
- Explicit complaints ("לא עזר", "לא עבד", "קר", "חיכינו שעה") → Negative for their aspect.
"""

SELF_CORRECTION_PROMPT = """You are a JSON quality-control agent.
The previous analysis of the following review produced an internally inconsistent JSON result.

Specifically: {contradiction_description}

Your task:
- Read the original review carefully.
- Fix ONLY the logical inconsistency described above (score vs overall_sentiment, or vice-versa).
- Keep all other fields as close to the original as possible.
- Return ONLY the corrected JSON object — no extra text.

Original review:
\"\"\"{review_text}\"\"\"

Faulty JSON:
{faulty_json}
"""


# ---------------------------------------------------------------------------
# Stage 2: analyzeReview
# ---------------------------------------------------------------------------

def analyzeReview(review_text: str) -> dict:
    """
    Sends the review to the ABSA LLM in JSON mode.
    Returns the parsed dict (guaranteed JSON by response_format).
    """
    client = OpenAI()
    response = client.chat.completions.create(
        model=MODEL,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": REVIEW_ANALYZER_PROMPT},
            {"role": "user", "content": review_text},
        ],
    )
    raw = response.choices[0].message.content
    return json.loads(raw)


# ---------------------------------------------------------------------------
# Stage 3: validateAndRefine
# ---------------------------------------------------------------------------

def _detect_contradiction(analysis: dict) -> str | None:
    """
    Returns a human-readable description of any contradiction found,
    or None if the analysis is internally consistent.
    """
    sentiment = analysis.get("overall_sentiment", "")
    score = analysis.get("score", 5)

    if sentiment == "Positive" and score < 5:
        return f"overall_sentiment is 'Positive' but score is only {score}/10 (should be ≥5 for Positive)."
    if sentiment == "Negative" and score > 6:
        return f"overall_sentiment is 'Negative' but score is {score}/10 (should be ≤6 for Negative)."
    if sentiment == "Neutral" and (score <= 2 or score >= 9):
        return f"overall_sentiment is 'Neutral' but score is {score}/10 (extreme scores don't match Neutral)."
    return None


def validateAndRefine(review_text: str, analysis: dict) -> dict:
    """
    Programmatic sanity check.  If a contradiction is found, calls the LLM
    once more to fix it.  Returns the (possibly corrected) analysis dict.
    """
    contradiction = _detect_contradiction(analysis)

    if contradiction is None:
        return analysis  # No correction needed

    print(f"\n  ⚠️  [Self-Correction] Contradiction detected: {contradiction}")
    print("  🔄  Triggering correction LLM call...")

    client = OpenAI()
    correction_prompt = SELF_CORRECTION_PROMPT.format(
        contradiction_description=contradiction,
        review_text=review_text,
        faulty_json=json.dumps(analysis, ensure_ascii=False, indent=2),
    )

    response = client.chat.completions.create(
        model=MODEL,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": correction_prompt},
            {"role": "user", "content": "Please return the corrected JSON only."},
        ],
    )
    corrected_raw = response.choices[0].message.content
    corrected = json.loads(corrected_raw)
    print("  ✅  Correction applied.")
    return corrected


# ---------------------------------------------------------------------------
# Pretty Printer
# ---------------------------------------------------------------------------

def format_review_output(analysis: dict) -> str:
    """Formats the structured JSON into a clean, readable console output."""
    lines = [
        "\n📋  Analyzing Review...\n",
        f"📝  Summary: {analysis.get('summary', 'N/A')}",
        f"😐  Overall Sentiment: {analysis.get('overall_sentiment', 'N/A')}",
        f"⭐  Score: {analysis.get('score', 'N/A')}/10",
        "\n🔍  Detailed Aspects:",
    ]

    for i, aspect in enumerate(analysis.get("aspects", []), start=1):
        topic = aspect.get("topic", "Unknown")
        sentiment = aspect.get("sentiment", "")
        detail = aspect.get("detail", "")
        emoji = {"Positive": "✅", "Negative": "❌", "Neutral": "➖"}.get(sentiment, "•")
        lines.append(f"  {i}. {topic} ({sentiment}) {emoji}: \"{detail}\"")

    return "\n".join(lines)

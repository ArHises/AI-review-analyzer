"""
demo_self_correction.py
=======================
Demonstrates Stage 3 (Self-Correction) by injecting an artificially
contradictory JSON (sentiment=Positive, score=2) and running it
through validateAndRefine() to show the correction mechanism.

Run:
    python demo_self_correction.py
"""

import sys
import json
sys.stdout.reconfigure(encoding="utf-8")  # Fix Hebrew output on Windows

from dotenv import load_dotenv
from src.review_pipeline import validateAndRefine, format_review_output

load_dotenv()

REVIEW = "שירות מהיר, אוכל טעים, מחיר קצת גבוה אבל בסך הכל חוויה נהדרת."

# Artificially contradictory JSON: Positive sentiment but score=2
FAULTY_ANALYSIS = {
    "summary": "Excellent food and service despite high prices.",
    "overall_sentiment": "Positive",
    "score": 2,              # ← contradiction: Positive should be ≥5
    "aspects": [
        {"topic": "Service", "sentiment": "Positive", "detail": "שירות מהיר"},
        {"topic": "Food",    "sentiment": "Positive", "detail": "אוכל טעים"},
        {"topic": "Price",   "sentiment": "Negative", "detail": "מחיר קצת גבוה"},
    ],
}

print("=" * 60)
print("DEMO: Self-Correction Layer (Stage 3)")
print("=" * 60)
print(f"\nReview: {REVIEW}\n")
print("Injected faulty JSON (artificial contradiction):")
print(json.dumps(FAULTY_ANALYSIS, ensure_ascii=False, indent=2))
print("\n--- Running validateAndRefine() ---")

corrected = validateAndRefine(REVIEW, FAULTY_ANALYSIS)

print("\nCorrected JSON:")
print(json.dumps(corrected, ensure_ascii=False, indent=2))
print("\nFormatted output:")
print(format_review_output(corrected))

# קובץ לוג — דוגמאות הרצה מלאות
# HW03: Review Summarizer & Insight Extraction
# ================================================
# כל דוגמה כוללת: קלט המשתמש, לוגים של הראוטר, ופלט מלא מהקונסול.
# ================================================


==============================================================
מקרה 1 — ביקורת רגילה: מלון
==============================================================

User: The room was huge and clean, but the air conditioner didn't work and the receptionist was impatient.

--> [Router] Intent: analyzeReview | Confidence: 0.98
--> [Handoff] Active Agent: Review Pipeline | Extracted Params: reviewText = "The room was huge and clean, but the air conditioner didn't work and the receptionist was impatient."

📋  Analyzing Review...

📝  Summary: The room was spacious and clean, but poor air conditioning and an impatient receptionist hurt the overall experience.
😐  Overall Sentiment: Mixed
⭐  Score: 5/10

🔍  Detailed Aspects:
  1. Room Size (Positive) ✅: "The room was huge"
  2. Cleanliness (Positive) ✅: "clean"
  3. Air Conditioning (Negative) ❌: "the air conditioner didn't work"
  4. Service (Negative) ❌: "the receptionist was impatient"

Bot:
📋  Analyzing Review...

📝  Summary: The room was spacious and clean, but poor air conditioning and an impatient receptionist hurt the overall experience.
😐  Overall Sentiment: Mixed
⭐  Score: 5/10

🔍  Detailed Aspects:
  1. Room Size (Positive) ✅: "The room was huge"
  2. Cleanliness (Positive) ✅: "clean"
  3. Air Conditioning (Negative) ❌: "the air conditioner didn't work"
  4. Service (Negative) ❌: "the receptionist was impatient"

[Self-Correction] No contradiction detected. Output accepted as-is.

Raw JSON returned by Stage 2:
{
  "summary": "The room was spacious and clean, but poor air conditioning and an impatient receptionist hurt the overall experience.",
  "overall_sentiment": "Mixed",
  "score": 5,
  "aspects": [
    { "topic": "Room Size",        "sentiment": "Positive", "detail": "The room was huge" },
    { "topic": "Cleanliness",      "sentiment": "Positive", "detail": "clean" },
    { "topic": "Air Conditioning", "sentiment": "Negative", "detail": "the air conditioner didn't work" },
    { "topic": "Service",          "sentiment": "Negative", "detail": "the receptionist was impatient" }
  ]
}


==============================================================
מקרה 2 — ביקורת מורכבת עם סלנג ישראלי וסרקזם
==============================================================

User: תקשיב, מעולם לא אכלתי המבורגר כזה, פשוט וואו! אבל המחיר? שחיטה. וממש תודה למארחת שגלגלה עיניים כשביקשנו עוד מפיות.

--> [Router] Intent: analyzeReview | Confidence: 0.97
--> [Handoff] Active Agent: Review Pipeline | Extracted Params: reviewText = "תקשיב, מעולם לא אכלתי המבורגר כזה, פשוט וואו! אבל המחיר? שחיטה. וממש תודה למארחת שגלגלה עיניים כשביקשנו עוד מפיות."

📋  Analyzing Review...

📝  Summary: אוכל יוצא דופן אבל המחיר גבוה מדי והמארחת הפגינה גישה לא אדיבה.
😐  Overall Sentiment: Mixed
⭐  Score: 6/10

🔍  Detailed Aspects:
  1. Food (Positive) ✅: "מעולם לא אכלתי המבורגר כזה, פשוט וואו"
  2. Price (Negative) ❌: "המחיר? שחיטה" — slang: "שחיטה" = outrageously expensive
  3. Service (Negative) ❌: "ממש תודה למארחת שגלגלה עיניים" — sarcasm detected: eye-roll is dismissive attitude

Bot:
📋  Analyzing Review...

📝  Summary: אוכל יוצא דופן אבל המחיר גבוה מדי והמארחת הפגינה גישה לא אדיבה.
😐  Overall Sentiment: Mixed
⭐  Score: 6/10

🔍  Detailed Aspects:
  1. Food (Positive) ✅: "מעולם לא אכלתי המבורגר כזה, פשוט וואו"
  2. Price (Negative) ❌: "המחיר? שחיטה"
  3. Service (Negative) ❌: "ממש תודה למארחת שגלגלה עיניים" (סרקזם — זוהה כשלילי)

[Self-Correction] No contradiction detected. Output accepted as-is.

Raw JSON returned by Stage 2:
{
  "summary": "אוכל יוצא דופן אבל המחיר גבוה מדי והמארחת הפגינה גישה לא אדיבה.",
  "overall_sentiment": "Mixed",
  "score": 6,
  "aspects": [
    { "topic": "Food",    "sentiment": "Positive", "detail": "מעולם לא אכלתי המבורגר כזה, פשוט וואו" },
    { "topic": "Price",   "sentiment": "Negative", "detail": "המחיר? שחיטה" },
    { "topic": "Service", "sentiment": "Negative", "detail": "ממש תודה למארחת שגלגלה עיניים" }
  ]
}


==============================================================
מקרה 3 — הדגמת Self-Correction (סתירה מלאכותית)
==============================================================

הערה: מקרה זה מדגים את מנגנון ה-Self-Correction.
הופעל דרך: python demo_self_correction.py
הסקריפט מחדיר ידנית JSON עם סתירה פנימית
(sentiment=Positive, score=2) לפני קריאת validateAndRefine().

ביקורת:
"שירות מהיר, אוכל טעים, מחיר קצת גבוה אבל בסך הכל חוויה נהדרת."

--- JSON פגום שנוצר באופן מלאכותי ---
{
  "summary": "Excellent food and service despite high prices.",
  "overall_sentiment": "Positive",
  "score": 2,
  "aspects": [
    { "topic": "Service", "sentiment": "Positive", "detail": "שירות מהיר" },
    { "topic": "Food",    "sentiment": "Positive", "detail": "אוכל טעים" },
    { "topic": "Price",   "sentiment": "Negative", "detail": "מחיר קצת גבוה" }
  ]
}

--- פלט לוג בזמן ריצה (LIVE OUTPUT) ---

  ⚠️  [Self-Correction] Contradiction detected: overall_sentiment is 'Positive' but score is only 2/10 (should be ≥5 for Positive).
  🔄  Triggering correction LLM call...
  ✅  Correction applied.

--- JSON מתוקן שהוחזר על ידי ה-LLM (LIVE OUTPUT) ---
{
  "summary": "Excellent food and service despite high prices.",
  "overall_sentiment": "Positive",
  "score": 8,
  "aspects": [
    { "topic": "Service", "sentiment": "Positive", "detail": "שירות מהיר" },
    { "topic": "Food",    "sentiment": "Positive", "detail": "אוכל טעים" },
    { "topic": "Price",   "sentiment": "Negative", "detail": "מחיר קצת גבוה" }
  ]
}

פלט קונסול סופי (LIVE OUTPUT):

📋  Analyzing Review...

📝  Summary: Excellent food and service despite high prices.
😐  Overall Sentiment: Positive
⭐  Score: 8/10

🔍  Detailed Aspects:
  1. Service (Positive) ✅: "שירות מהיר"
  2. Food (Positive) ✅: "אוכל טעים"
  3. Price (Negative) ❌: "מחיר קצת גבוה"

--- סיכום ---
הסתירה שזוהתה: overall_sentiment=Positive, score=2 (ציון נמוך מדי לסנטימנט חיובי)
הפעולה שבוצעה: קריאת LLM שלישית עם תיאור הסתירה + ה-JSON הפגום
התוצאה: score תוקן מ-2 ל-8 — ציון עקבי עם סנטימנט "Positive"

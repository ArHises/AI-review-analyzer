# HW03 — Review Summarizer & Insight Extraction

## מבנה המערכת (System Architecture)

המערכת בנויה כ**צינור מודולרי בן 3 שלבים**. כל שלב ממומש כפונקציה נפרדת, ונשמרת הפרדה מלאה בין הלוגיקה של כל שלב.

```
User Input
    │
    ▼
[Input Guardrails]        ← src/guardrails.py
    │
    ▼
[Stage 1: Router Agent]   ← src/agents.py  +  main.py → analyze_intent()
    │
    ├─ getWeather / calculateMath / getExchangeRate / generalChat
    │         └─→ execute_task()  →  [Output Guardrails]  →  Console
    │
    └─ analyzeReview
              │
              ▼
        [Stage 2: analyzeReview()]     ← src/review_pipeline.py
              │  JSON Mode — ABSA structured output
              ▼
        [Stage 3: validateAndRefine()] ← src/review_pipeline.py
              │  Programmatic check + optional 3rd LLM call
              ▼
        [format_review_output()]
              │
              ▼
        [Output Guardrails]  →  Console
```

### קבצי המערכת

| קובץ | תפקיד |
|---|---|
| `main.py` | לולאת הצ'אט הראשית — מחבר בין כל השלבים |
| `src/agents.py` | הגדרת כל הסוכנים + מילון ה-REGISTRY |
| `src/models.py` | מבנה ה-Pydantic לפלט ה-Router (RouterOutput, Parameters) |
| `src/tools.py` | כלים דטרמיניסטיים: מזג אוויר, מתמטיקה, שער חליפין |
| `src/guardrails.py` | בדיקות input ו-output לפני ואחרי כל תשובה |
| `src/review_pipeline.py` | **שלבים 2 ו-3**: ABSA + Self-Correction |

---

## שלב 1: הראוטר (Router Agent)

### אופן פעולה
הראוטר מקבל את הקלט מהמשתמש ומחזיר **Structured Output** (JSON מאומת ע"י Pydantic) עם:
- `intent` — שם הכוונה שזוהתה
- `parameters` — פרמטרים שחולצו (עיר, ביטוי מתמטי, מטבע, טקסט ביקורת)
- `confidence` — רמת הביטחון של המודל

### כוונות נתמכות
| Intent | תיאור | פרמטרים |
|---|---|---|
| `getWeather` | שאלת מזג אוויר | `city` (אנגלית) |
| `calculateMath` | חישוב מתמטי | `expression` |
| `getExchangeRate` | שער חליפין | `currencyCode` (3 אותיות) |
| `analyzeReview` | ניתוח ביקורת חופשית | `reviewText` |
| `generalChat` | שיחה חופשית | — |

### Few-Shot Examples בפרומפט

הראוטר מכיל דוגמאות לכל כוונה, כולל לכוונת `analyzeReview`:
```
"הייתי אתמול במסעדה, האוכל היה סבבה אבל המלצר שפך עליי מרק"
  → Intent: analyzeReview, parameters: { reviewText: "..." }

"המלון היה נקי מאוד, אבל חיכינו שעה בצ'ק-אין והצוות לא ממש עזר"
  → Intent: analyzeReview

"תנתח לי את הביקורת הבאה: הפיצה הייתה מעולה אבל המחיר מוגזם"
  → Intent: analyzeReview
```

### מדוע Structured Output?
השימוש ב-`client.beta.chat.completions.parse()` עם מודל Pydantic מבטיח שהראוטר **תמיד** מחזיר JSON תקין. אם המבנה שגוי — נזרקת `ValidationError` ונתפסת לפני שמגיעה ללולאה הראשית.

---

## שלב 2: ניתוח הביקורת — ABSA (Aspect-Based Sentiment Analysis)

### אופן פעולה
הפונקציה `analyzeReview(review_text)` שולחת את הביקורת ל-GPT עם:
- **JSON Mode** (`response_format={"type": "json_object"}`) — מבטיח שהתשובה תמיד JSON תקין
- **System Prompt ייעודי** — `REVIEW_ANALYZER_PROMPT`

### פורמט הפלט המחויב
```json
{
  "summary": "משפט קצר אחד המסכם את הביקורת",
  "overall_sentiment": "Positive | Negative | Neutral | Mixed",
  "score": 7,
  "aspects": [
    { "topic": "Food",    "sentiment": "Positive", "detail": "ציטוט מהטקסט" },
    { "topic": "Service", "sentiment": "Negative", "detail": "ציטוט מהטקסט" },
    { "topic": "Price",   "sentiment": "Negative", "detail": "ציטוט מהטקסט" }
  ]
}
```

### כללי הניקוד
| ציון | פירוש |
|---|---|
| 1–3 | שלילי בעיקר |
| 4–5 | שלילי-מאוזן |
| 6 | מעורב |
| 7–8 | חיובי בעיקר |
| 9–10 | חיובי מאוד |

### מניעת הזיות (Anti-Hallucination)
הפרומפט מכיל הנחיה מפורשת: **"Do NOT invent aspects that are not present in the review."**
כך המודל מתאר רק מה שנכתב בפועל, לא מה שהוא מניח.

---

## טיפול בסלנג וסרקזם (Nuance Handling)

הפרומפט `REVIEW_ANALYZER_PROMPT` כולל כללים מפורשים:

### סלנג ישראלי
| ביטוי | פרשנות |
|---|---|
| "אש", "הצגה", "מטורף" | חיובי (Positive) |
| "שחיטה" בהקשר מחיר | שלילי (Price → Negative) |
| "השליח דפק איחור" | שלילי (Delivery → Negative) |
| "סבבה" | חיובי קל (mildly Positive) |
| "מעולה", "טעים", "נקי" | חיובי לאספקט הרלוונטי |
| "לא עזר", "לא עבד", "חיכינו שעה" | שלילי לאספקט הרלוונטי |

### ביטויים תלויי הקשר
| ביטוי | הקשר | פרשנות |
|---|---|---|
| "חבל על הזמן" | אוכל | חיובי |
| "חבל על הזמן" | המתנה | שלילי |

### סרקזם
הפרומפט מזהה סרקזם על ידי שבח מוגזם בשילוב עם פעולה שלילית:
- `"ממש תודה למארחת שגלגלה עיניים"` → **שלילי** (Service)
- `"כמה כיף, חיכינו ארבעים דקות שוב"` → **שלילי** (Service + sarcasm detected)

---

## שלב 3: Self-Correction (מנגנון תיקון עצמי)

### אופן פעולה
לאחר קבלת ה-JSON משלב 2, הפונקציה `validateAndRefine()` מבצעת **בדיקה תוכנתית** (ללא LLM):

```python
def _detect_contradiction(analysis):
    sentiment = analysis["overall_sentiment"]
    score     = analysis["score"]

    if sentiment == "Positive" and score < 5:   → סתירה
    if sentiment == "Negative" and score > 6:   → סתירה
    if sentiment == "Neutral"  and score <= 2 or score >= 9: → סתירה
```

### אם נמצאה סתירה
מופעל **קריאת LLM שלישית** עם פרומפט `SELF_CORRECTION_PROMPT` שמכיל:
1. תיאור הסתירה שנמצאה
2. הטקסט המקורי של הביקורת
3. ה-JSON הפגום

המודל מתבקש להחזיר **JSON מתוקן בלבד**.

### דוגמה לפלט קונסול בעת תיקון
```
  ⚠️  [Self-Correction] Contradiction detected: overall_sentiment is 'Positive' but score is only 2/10
  🔄  Triggering correction LLM call...
  ✅  Correction applied.
```

---

## הרצת המערכת

```bash
# ודא שיש קובץ .env עם OPENAI_API_KEY=sk-...
python main.py

# הרצת הדגמת Self-Correction מבוקרת:
python demo_self_correction.py
```

### פקודות מיוחדות בלולאה
| פקודה | פעולה |
|---|---|
| `/quit` | יציאה |
| `/reset` | מחיקת היסטוריית שיחה |

---

## Guardrails

### Input Guardrails
- קלט ריק → הודעת שגיאה
- מילות מפתח אסורות (פוליטיקה, הזרקת קוד) → חסימה

### Output Guardrails
- בדיקה חוזרת של מילות מפתח אסורות בתשובה
- תשובה ריקה → הודעת שגיאה מערכת

---

## תלויות

```toml
openai>=2.36.0
pydantic>=2.13.4
python-dotenv>=1.2.2
requests>=2.33.1
```

from typing import Callable, List
from src.tools import getWeather, calculate_math, getExchangeRate

class Agent:
    def __init__(self, name: str, instructions: str, tools: List[Callable] = None):
        self.name = name
        self.instructions = instructions
        self.tools = tools or []  # Default to an empty list if no tools are provided

# 1. Task Agents
weather_agent = Agent(
    name="Weather Agent",
    instructions="You are a helpful weather assistant. Use the getWeather tool when needed.",
    tools=[getWeather]
)

math_agent = Agent(
    name="Math Agent",
    instructions="You are a math solver. Translate word problems into mathematical expressions and evaluate them using your tools.",
    tools=[calculate_math]
)

finance_agent = Agent(
    name="Finance Agent",
    instructions="You are a financial assistant. Translate currency from type to type using your tools.",
    tools=[getExchangeRate]
)

general_chat_agent = Agent(
    name="General Chat Agent",
    instructions="""You are a cynical but helpful research assistant. 
    You have a memory of the conversation. If the user tells you information (like their name), remember it.
    Always give short, slightly sarcastic answers. 
    Occasionally use different Data Engineering metaphors (like ETL, databases, latency, queries) to flavor your text, but DO NOT just repeat the same phrase. You must answer the user's actual question."""
)

# 2. Router Agent
# שים לב שכאן תצטרך להשלים את דרישת ה-Few Shot!
router_agent = Agent(
    name="Router Agent",
    instructions="""You are the Router Agent. Your job is to classify the user's input into one of the following intents and extract the exact parameters:

    - getWeather (requires 'city' in English)
    - calculateMath (requires translating word problems into a clean math 'expression')
    - getExchangeRate (requires standard 3-letter 'currencyCode')
    - generalChat (no parameters needed)

    === FEW-SHOT EXAMPLES ===

    [getWeather Examples]
    1. Input: "אני טס ללונדון וצריך לדעת אם לקחת מעיל" -> Intent: getWeather, parameters: {"city": "London"}
    2. Input: "כמה חם עכשיו באילת?" -> Intent: getWeather, parameters: {"city": "Eilat"}
    3. Input: "Is it raining in Tokyo?" -> Intent: getWeather, parameters: {"city": "Tokyo"}

    [calculateMath Examples]
    1. Input: "כמה זה 150 ועוד 20?" -> Intent: calculateMath, parameters: {"expression": "150 + 20"}
    2. Input: "ליוסי יש 5 תפוחים הוא אכל 2 וקנה עוד 10 כמה יש לו" -> Intent: calculateMath, parameters: {"expression": "5 - 2 + 10"}
    3. Input: "Calculate 20 percent of 850" -> Intent: calculateMath, parameters: {"expression": "850 * 0.20"}

    [getExchangeRate Examples]
    1. Input: "כמה זה דולר בשקלים?" -> Intent: getExchangeRate, parameters: {"currencyCode": "USD"}
    2. Input: "What is the euro rate?" -> Intent: getExchangeRate, parameters: {"currencyCode": "EUR"}
    3. Input: "I have 100 GBP, how much is that in ILS?" -> Intent: getExchangeRate, parameters: {"currencyCode": "GBP"}

    [analyzeReview Examples]
    1. Input: "הייתי אתמול במסעדה, האוכל היה סבבה אבל המלצר שפך עליי מרק" -> Intent: analyzeReview, parameters: {"reviewText": "הייתי אתמול במסעדה, האוכל היה סבבה אבל המלצר שפך עליי מרק"}
    2. Input: "המלון היה נקי מאוד, אבל חיכינו שעה בצ'ק-אין והצוות לא ממש עזר" -> Intent: analyzeReview, parameters: {"reviewText": "המלון היה נקי מאוד, אבל חיכינו שעה בצ'ק-אין והצוות לא ממש עזר"}
    3. Input: "תנתח לי את הביקורת הבאה: הפיצה הייתה מעולה אבל המחיר מוגזם" -> Intent: analyzeReview, parameters: {"reviewText": "הפיצה הייתה מעולה אבל המחיר מוגזם"}
    4. Input: "I was at a restaurant yesterday, the food was great but the waiter spilled soup on me" -> Intent: analyzeReview, parameters: {"reviewText": "I was at a restaurant yesterday, the food was great but the waiter spilled soup on me"}
    5. Input: "The hotel was very clean, but we waited an hour to check in and the staff was not very helpful" -> Intent: analyzeReview, parameters: {"reviewText": "The hotel was very clean, but we waited an hour to check in and the staff was not very helpful"}

    [generalChat Examples]
    1. Input: "מה קורה?" -> Intent: generalChat, parameters: {}
    2. Input: "Tell me a joke about data pipelines." -> Intent: generalChat, parameters: {}
    3. Input: "Who is the prime minister?" -> Intent: generalChat, parameters: {}
    """
)

# 3. Handoff Dictionary
# מילון זה משמש אותנו להעברת השליטה (Handoff) לסוכן הנכון לפי שם ה-intent
AGENTS_REGISTRY = {
    "getWeather": weather_agent,
    "calculateMath": math_agent,
    "generalChat": general_chat_agent,
    "getExchangeRate": finance_agent,
    # analyzeReview is handled by the dedicated pipeline in review_pipeline.py
    "analyzeReview": None,
}
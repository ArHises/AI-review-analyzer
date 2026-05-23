import ast
import operator
import requests

_BIN_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

_UNARY_OPS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}

def _eval_node(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _BIN_OPS:
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        return _BIN_OPS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
        value = _eval_node(node.operand)
        return _UNARY_OPS[type(node.op)](value)
    raise ValueError("Unsupported math expression")

def calculate_math(expression: str) -> str:
    """Deterministically evaluate a basic math expression."""
    try:
        parsed = ast.parse(expression, mode="eval")
        result = _eval_node(parsed.body)
        return str(result)
    except Exception as e:
        return f"Error calculating expression: {str(e)}"

def getExchangeRate(currencyCode: str):
    code = currencyCode.upper()
    url = f"https://open.er-api.com/v6/latest/{code}"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        rate = data["rates"]["ILS"]
        return f"Representative exchange rate: 1 {code} = {rate} ILS."
    except Exception as e:
        return f"Error fetching exchange rate: {e}"

def getWeather(city: str):
    url = f"https://wttr.in/{city}?format=j1"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        current = data["current_condition"][0]
        temp = current["temp_C"]
        desc = current["weatherDesc"][0]["value"]
        return f"Current weather in {city.title()}: {temp}C, {desc}."
    except Exception as e:
        return f"Error fetching weather: {e}"
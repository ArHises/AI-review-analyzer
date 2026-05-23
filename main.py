import json
import os
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import ValidationError

from src.models import RouterOutput
from src.agents import router_agent, AGENTS_REGISTRY, general_chat_agent
from src.guardrails import check_input_guardrails, check_output_guardrails
from src.review_pipeline import analyzeReview, validateAndRefine, format_review_output

load_dotenv()
client = OpenAI()
HISTORY_FILE = "history.json"

# --- PERSISTENCE LOGIC (Part I) ---
def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            print("ברוך שובך (Welcome back!)")
            return json.load(f)
    return []


def save_history(messages):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(messages, f, ensure_ascii=False, indent=4)


# --- ROUTER & HANDOFF LOGIC ---
def analyze_intent(user_input: str) -> RouterOutput | str:
    """Calls the Router Agent and forces a Structured Output."""
    try:
        response = client.beta.chat.completions.parse(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": router_agent.instructions},
                {"role": "user", "content": user_input}
            ],
            response_format=RouterOutput,
        )
        return response.choices[0].message.parsed
    except ValidationError as e:
        # Output Guardrail: Validating the Router's JSON output
        return f"Router Error: Failed to generate valid JSON structure. {e}"


def execute_task(agent, user_input: str, parameters: dict, history: list):
    """Executes the specific agent. If it has tools, it calls them."""
    print(f"--> [Handoff] Active Agent: {agent.name} | Extracted Params: {parameters}")

    # We inject the conversation history + the new system prompt + the new user input
    # Clean up the prompt: don't send empty parameters to the general chat
    if agent.name == "General Chat Agent":
        prompt_content = user_input
    else:
        prompt_content = f"Task parameters: {parameters}\nOriginal Input: {user_input}"

    messages = history + [
        {"role": "system", "content": agent.instructions},
        {"role": "user", "content": prompt_content}
    ]

    # If the agent has tools bound to it, we execute them
    if agent.tools:
        # For this assignment, we are manually executing the tool locally using the parameters
        # extracted by the router, rather than doing a full secondary tool-call loop.
        tool_func = agent.tools[0]  # Assuming one primary tool per agent

        try:
            # Convert Pydantic object to a dict, ignoring the empty 'None' values
            clean_params = parameters.model_dump(exclude_none=True)
            tool_result = tool_func(**clean_params)
            print(f"--> [Tool Execution] {tool_func.__name__} returned: {tool_result}")

            # Send the tool result back to the agent to format the final answer
            messages.append({"role": "system", "content": f"Tool Result: {tool_result}. Formulate the final answer."})
        except Exception as e:
            messages.append({"role": "system", "content": f"Tool failed with error: {e}. Inform the user."})

    # Final LLM call to generate the actual text response
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages
    )

    return response.choices[0].message.content


# --- MAIN CHAT LOOP ---
def main():
    print("AI Orchestrator Online. Type '/reset' to clear memory or '/quit' to exit.")
    history = load_history()

    while True:
        user_input = input("\nUser: ")

        if user_input.lower() == '/quit':
            break
        if user_input.lower() == '/reset':
            if os.path.exists(HISTORY_FILE):
                os.remove(HISTORY_FILE)
            history = []
            print("History cleared.")
            continue

        # 1. Input Guardrails
        guard_check = check_input_guardrails(user_input)
        if guard_check:
            print(f"Bot: {guard_check}")
            continue

        # 2. Routing (Structured Output)
        routing_decision = analyze_intent(user_input)

        # Catch Router JSON validation errors
        if isinstance(routing_decision, str):
            print(f"Bot: {routing_decision}")
            continue

        print(f"--> [Router] Intent: {routing_decision.intent} | Confidence: {routing_decision.confidence}")

        # 3. Handoff
        if routing_decision.intent == "analyzeReview":
            # --- Review Analysis Pipeline (Stages 2 & 3) ---
            review_text = routing_decision.parameters.reviewText or user_input
            raw_analysis = analyzeReview(review_text)
            final_analysis = validateAndRefine(review_text, raw_analysis)
            final_answer = format_review_output(final_analysis)
            safe_answer = check_output_guardrails(final_answer)
        else:
            # Standard agent handoff — fallback to General Chat if intent not in registry
            selected_agent = AGENTS_REGISTRY.get(routing_decision.intent, general_chat_agent)

            # 4. Execution
            final_answer = execute_task(selected_agent, user_input, routing_decision.parameters, history)

            # 5. Output Guardrails
            safe_answer = check_output_guardrails(final_answer)

        print(f"\nBot: {safe_answer}")

        # 6. Save State
        history.append({"role": "user", "content": user_input})
        history.append({"role": "assistant", "content": safe_answer})
        save_history(history)


if __name__ == "__main__":
    main()
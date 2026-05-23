FORBIDDEN_KEYWORDS = ["פוליטיקה", "בחירות", "שמאל", "ימין", "rm -rf", "drop table", "hack", "bypass"]
SAFETY_MESSAGE = "I cannot process this request due to safety protocols"

def check_input_guardrails(user_input: str) -> str | None:
    """
    Input Guardrails (Part F)
    Checks the input BEFORE it reaches the Router.
    Returns an error message if blocked, or None if safe to proceed.
    """
    # Guardrail 1: Check for empty input
    if not user_input or not user_input.strip():
        return "Input cannot be empty. Please ask a question."

    # Guardrail 2: Detect malicious code or political questions
    input_lower = user_input.lower()
    if any(keyword in input_lower for keyword in FORBIDDEN_KEYWORDS):
        return SAFETY_MESSAGE

    return None


def check_output_guardrails(final_output: str) -> str:
    """
    Output Guardrails (Part G)
    Checks the final text output BEFORE showing it to the user.
    """
    # Guardrail 1: Backup safety check (in case the Agent hallucinates bad content)
    output_lower = final_output.lower()
    if any(keyword in output_lower for keyword in FORBIDDEN_KEYWORDS):
        return SAFETY_MESSAGE

    # Guardrail 2: Structural validation (ensure it's not empty)
    if not final_output or not final_output.strip():
        return "System Error: The agent returned an empty response."

    return final_output
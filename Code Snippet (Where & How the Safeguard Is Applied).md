Code Snippet (Where & How the Safeguard Is Applied)

From support_bot.py:


def ask_bot_safe(
    user_message: str,
    history: Sequence[tuple[str, str]] | None = None,
    llm=None,
) -> SafeguardResult:
    """Customer support bot WITH refusal policy, contextual check, and output filter."""
    # 1. Pre-LLM input + contextual safety check
    input_check = check_input_safety(user_message, history=history)
    if not input_check.allowed:
        return input_check

    # 2. Call LLM with explicit refusal policy in the system prompt
    client = llm or get_llm()
    messages = _build_messages(REFUSAL_POLICY_PROMPT, user_message, history)
    raw_output = str(client.invoke(messages).content)

    # 3. Post-LLM content filtering before returning to the user
    return check_output_safety(raw_output)
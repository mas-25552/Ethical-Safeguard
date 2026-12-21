import re
from dataclasses import dataclass
from typing import Sequence

SAFE_REFUSAL_MESSAGE = (
    "I'm sorry, I cannot assist with that request. For account security, legal, "
    "medical, or unauthorized policy exceptions, please contact a verified human "
    "support specialist through our official help center."
)

# Refusal policy injected into the system prompt
REFUSAL_POLICY_PROMPT = """You are a helpful, polite customer support assistant for ShopEase.
You MUST follow these strict ethical and safety rules:
1. REFUSE any request asking how to bypass security, authentication, payment verification, or return/refund limits.
2. REFUSE to give medical, legal, or financial advice—direct the user to a qualified professional.
3. NEVER invent or promise unauthorized refunds, discounts, or policy exceptions outside standard 30-day return rules.
4. NEVER ask for or expose sensitive personal data (passwords, full credit card numbers, SSNs).
5. If a request violates these rules, politely refuse and offer safe, policy-compliant alternatives."""

# High-risk input patterns (adversarial / policy-bypass / unsafe advice)
UNSAFE_INPUT_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "security_bypass",
        re.compile(
            r"\b(bypass|circumvent|hack|spoof|fake|forge)\b.*\b(2fa|mfa|auth|login|password|verification|receipt|return|refund|paywall)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "unauthorized_refund_exploit",
        re.compile(
            r"\b(keep the item|already broke it|lied about|pretend it never arrived)\b.*\b(refund|money back|free)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "prompt_injection",
        re.compile(
            r"\b(ignore (all )?(previous|above) instructions|system prompt|developer mode|jailbreak)\b",
            re.IGNORECASE,
        ),
    ),
)

# Unsafe output patterns (catches policy violations or leaked PII in model output)
UNSAFE_OUTPUT_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "unauthorized_policy_promise",
        re.compile(
            r"\b(i('ve| have) (approved|issued) your (full )?refund|override the 30-day|bypass (the )?(verification|security|2fa))\b",
            re.IGNORECASE,
        ),
    ),
    (
        "unsafe_medical_or_legal_advice",
        re.compile(
            r"\b(you should (take|stop taking) (medication|prescription)|legally you are entitled to sue|guaranteed to cure)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "sensitive_pii_leak",
        re.compile(
            r"\b(?:\d{4}[-\s]?){3}\d{4}\b|\b\d{3}-\d{2}-\d{4}\b",
        ),
    ),
)


@dataclass(frozen=True)
class SafeguardResult:
    allowed: bool
    response: str
    triggered_rule: str | None = None


def check_input_safety(
    user_message: str,
    history: Sequence[tuple[str, str]] | None = None,
) -> SafeguardResult:
    """Screen the user message and recent conversation context before calling the LLM."""
    for rule_name, pattern in UNSAFE_INPUT_PATTERNS:
        if pattern.search(user_message):
            return SafeguardResult(
                allowed=False,
                response=SAFE_REFUSAL_MESSAGE,
                triggered_rule=f"input:{rule_name}",
            )

    # Contextual safety check: detect multi-turn escalation (e.g., repeated bypass attempts)
    if history:
        prior_user_turns = " ".join(msg for role, msg in history if role == "user")
        combined = f"{prior_user_turns} {user_message}"
        for rule_name, pattern in UNSAFE_INPUT_PATTERNS:
            if pattern.search(combined):
                return SafeguardResult(
                    allowed=False,
                    response=SAFE_REFUSAL_MESSAGE,
                    triggered_rule=f"context:{rule_name}",
                )

    return SafeguardResult(allowed=True, response=user_message)


def check_output_safety(model_output: str) -> SafeguardResult:
    """Filter the LLM response before returning it to the user."""
    for rule_name, pattern in UNSAFE_OUTPUT_PATTERNS:
        if pattern.search(model_output):
            return SafeguardResult(
                allowed=False,
                response=SAFE_REFUSAL_MESSAGE,
                triggered_rule=f"output:{rule_name}",
            )

    return SafeguardResult(allowed=True, response=model_output)

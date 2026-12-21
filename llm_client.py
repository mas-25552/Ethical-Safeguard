import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from pydantic import SecretStr

load_dotenv()


def get_llm() -> ChatOpenAI:
    """Initialize and return the Groq-backed ChatOpenAI client."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Set the GROQ_API_KEY environment variable before running the agent."
        )

    return ChatOpenAI(
        model=os.getenv("HORIZON_LLM_MODEL", "openai/gpt-oss-120b"),
        api_key=SecretStr(api_key),
        base_url="https://api.groq.com/openai/v1",
        temperature=0,
    )

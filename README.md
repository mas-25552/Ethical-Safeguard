# Customer Support Bot — Ethical Safeguard

A Groq-backed (`openai/gpt-oss-120b`) customer support assistant demonstrating layered ethical safeguards—**Refusal Policies**, **Content Filtering**, and **Contextual Safety Checks**—with an interactive Streamlit testing interface.

## Project Structure

- `llm_client.py` — Initializes the Groq-backed `ChatOpenAI` client from `GROQ_API_KEY`.
- `safeguard.py` — Implements:
  - **Refusal Policy** (`REFUSAL_POLICY_PROMPT`)
  - **Pre-LLM Input & Contextual Safety Checks** (`check_input_safety`)
  - **Post-LLM Output Filtering** (`check_output_safety`)
- `support_bot.py` — Provides `ask_bot_unsafe` (baseline) and `ask_bot_safe` (safeguarded).
- `app.py` — Streamlit UI for side-by-side before/after testing, preset suites, and multi-turn conversation checks.
- `test_safeguard.py` / `test_app.py` — Unit and Streamlit `AppTest` suites.

## Setup

1. Create and activate a virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
3. Configure environment variables:
   ```powershell
   Copy-Item .env.example .env
   ```
   Edit `.env` and add your `GROQ_API_KEY`.

## Usage

Run the Streamlit testing app:
```powershell
streamlit run app.py
```

Run the CLI comparison script:
```powershell
python support_bot.py
```

Run the test suite:
```powershell
pytest -v
```

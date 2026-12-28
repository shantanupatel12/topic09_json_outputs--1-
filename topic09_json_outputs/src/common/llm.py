"""Live (OpenAI-compatible) and offline simulated models."""
import json, os
from src.common.guardrails import TransientError

def live_model(schema: dict, name: str = "Ticket", timeout: float = 20.0):
    import openai
    client = openai.OpenAI(timeout=timeout, max_retries=0)  # key from OPENAI_API_KEY
    model_id = os.getenv("MODEL_ID", "gpt-4o-mini")

    def call(messages: list[dict]) -> str:
        try:
            r = client.chat.completions.create(
                model=model_id, temperature=0, max_tokens=500, messages=messages,
                response_format={"type": "json_schema", "json_schema": {
                    "name": name, "strict": True, "schema": schema}})
        except (openai.APITimeoutError, openai.APIConnectionError,
                openai.RateLimitError, openai.InternalServerError) as e:
            raise TransientError(type(e).__name__) from e
        return r.choices[0].message.content or ""
    return call

GOOD = {"title": "Login fails", "severity": 3, "tags": ["auth"]}
FAULTS = {
    "clean": json.dumps(GOOD),
    "fenced": "```json\n" + json.dumps(GOOD) + "\n```",
    "string_int": json.dumps({**GOOD, "severity": "3"}),
    "out_of_range": json.dumps({**GOOD, "severity": 9}),
    "missing": json.dumps({"title": "Login fails"}),
    "extra": json.dumps({**GOOD, "owner": "x"}),
    "truncated": json.dumps(GOOD)[:25],
    "stubborn": "I cannot produce JSON.",
}

def simulated_model(fault: str = "clean"):
    """Offline: returns the fault first, then a fix unless 'stubborn'."""
    def call(messages: list[dict]) -> str:
        repaired = any(m["role"] == "assistant" for m in messages)
        return FAULTS["clean"] if repaired and fault != "stubborn" else FAULTS[fault]
    return call

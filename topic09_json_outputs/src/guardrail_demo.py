"""Produce log evidence for every guardrail."""
import time
from src.common.guardrails import BudgetExceeded, TransientError, call_with_retry, check_budget
from src.common.llm import simulated_model
from src.common.loop import InvalidOutput, RepairFailed, repair_loop
from src.common.trace import Tracer

def reject(raw: str):
    raise InvalidOutput("not valid")

tracer = Tracer("guardrails")
msgs = [{"role": "user", "content": "x" * 600}]
for label, fn in [
    ("budget", lambda: check_budget(msgs, 50, tracer)),
    ("timeout+retry", lambda: call_with_retry(lambda: time.sleep(0.2), tracer, timeout=0.05, base_delay=0.05)),
    ("step limit+quarantine", lambda: repair_loop(simulated_model("stubborn"), msgs[:], reject, tracer)),
]:
    try:
        fn()
    except (BudgetExceeded, TransientError, RepairFailed) as e:
        print(f"{label}: {e}")
for row in tracer.events:
    print({k: v for k, v in row.items() if k not in ("ts", "run")})

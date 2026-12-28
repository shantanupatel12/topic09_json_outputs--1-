"""Generic validate-and-repair loop. Never returns unvalidated output."""
from typing import Callable, TypeVar
from src.common.guardrails import call_with_retry, check_budget
from src.common.trace import Tracer

T = TypeVar("T")
Model = Callable[[list[dict]], str]

class InvalidOutput(ValueError): pass

class RepairFailed(RuntimeError):
    def __init__(self, message: str, quarantined: list[str]) -> None:
        super().__init__(message)
        self.quarantined = quarantined

def repair_loop(model: Model, messages: list[dict], validate: Callable[[str], T],
                tracer: Tracer, max_retries: int = 3, budget: int = 4000,
                timeout: float = 20.0, base_delay: float = 0.5) -> T:
    """One first attempt plus up to max_retries repairs."""
    msgs, bad = list(messages), []
    steps = max_retries + 1
    for step in range(1, steps + 1):
        check_budget(msgs, budget, tracer)
        raw = call_with_retry(lambda: model(msgs), tracer,
                              timeout=timeout, base_delay=base_delay)
        tracer.log("model_call", step=step, raw=raw[:300])
        try:
            result = validate(raw)
            tracer.log("validated", step=step)
            return result
        except InvalidOutput as e:
            bad.append(raw)
            tracer.log("quarantined", step=step, error=str(e)[:300], raw=raw[:300])
            msgs += [{"role": "assistant", "content": raw},
                     {"role": "user", "content": f"Invalid: {e}. Return corrected JSON only."}]
    tracer.log("step_limit_reached", limit=steps)
    raise RepairFailed(f"step limit {steps} reached", bad)

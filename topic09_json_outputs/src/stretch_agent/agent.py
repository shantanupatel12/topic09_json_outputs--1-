"""Stretch: a validated ticket decides the agent's next action."""
from src.common.llm import simulated_model
from src.common.loop import RepairFailed
from src.common.trace import Tracer
from src.task2_structured.structured import extract

def run_agent(goal: str, model, max_steps: int = 3) -> str:
    tracer = Tracer("stretch_agent")
    try:
        ticket = extract(goal, model, tracer, max_retries=max_steps - 1)
    except RepairFailed:
        action = "ask_human"
    else:
        action = "page_oncall" if ticket.severity >= 4 else "add_to_backlog"
    tracer.log("tool_call", tool=action)
    return action

if __name__ == "__main__":
    for fault in ("clean", "stubborn"):
        print(fault, "->", run_agent("Login is broken", simulated_model(fault)))

"""Task 3: repair success, then a quarantined failure at the step limit."""
from src.common.llm import simulated_model
from src.common.loop import RepairFailed
from src.common.trace import Tracer
from src.task2_structured.structured import extract

if __name__ == "__main__":
    for fault in ("missing", "stubborn"):
        tracer = Tracer("task3_repair")
        try:
            print(fault, "->", extract("Login is broken", simulated_model(fault), tracer))
        except RepairFailed as e:
            print(fault, "->", e, "| quarantined:", len(e.quarantined))

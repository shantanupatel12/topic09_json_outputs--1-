"""Success and failure case per task (needs pydantic)."""
import pytest
from src.common.llm import simulated_model
from src.common.loop import InvalidOutput, RepairFailed
from src.common.trace import Tracer
from src.task1_schema.schema import Ticket, ticket_schema
from src.task2_structured.structured import extract, strict_schema
from src.task4_coercion.coercion import make_validator
from src.task5_fuzz.fuzz import run
from src.stretch_agent.agent import run_agent

def test_schema_success():
    assert set(ticket_schema()["required"]) == {"title", "severity", "tags"}

def test_schema_failure():
    with pytest.raises(ValueError):
        Ticket(title="a", severity=6, tags=[])

def test_structured_success():
    s = strict_schema(ticket_schema())
    assert s["additionalProperties"] is False
    assert extract("x", simulated_model()).severity == 3

def test_structured_failure():
    with pytest.raises(RepairFailed):
        extract("x", simulated_model("stubborn"))

def test_repair_success():
    assert extract("x", simulated_model("missing")).tags == ["auth"]

def test_repair_failure():
    with pytest.raises(RepairFailed):
        extract("x", simulated_model("stubborn"), max_retries=1)

def test_coercion_success():
    raw = '{"title":"a","severity":5,"tags":[]}'
    assert make_validator(Tracer("t"))(raw).severity == 5

def test_coercion_failure_is_logged():
    tracer = Tracer("t")
    with pytest.raises(InvalidOutput):
        make_validator(tracer)('{"title":"a","severity":"5","tags":[]}')
    assert tracer.events[-1]["event"] == "coercion_rejected"

def test_fuzz_success():
    r = run(100)
    assert r["success_after_repair_pct"] >= r["success_before_repair_pct"]

def test_fuzz_failure_cases_stay_failed():
    assert run(100)["success_after_repair_pct"] < 100

def test_agent_changes_behaviour():
    assert run_agent("x", simulated_model()) == "add_to_backlog"
    assert run_agent("x", simulated_model("stubborn")) == "ask_human"

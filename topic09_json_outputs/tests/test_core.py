"""Standard-library tests for the loop and guardrails."""
import json, time, unittest
from src.common.guardrails import BudgetExceeded, TransientError, call_with_retry, with_timeout
from src.common.llm import simulated_model
from src.common.loop import InvalidOutput, RepairFailed, repair_loop
from src.common.trace import Tracer

MSG = [{"role": "user", "content": "login fails"}]

def validate(raw):
    try:
        data = json.loads(raw)
        assert type(data["severity"]) is int
        return data
    except (ValueError, KeyError, AssertionError) as e:
        raise InvalidOutput(type(e).__name__)

def run(fault, **kw):
    return repair_loop(simulated_model(fault), MSG, validate, Tracer("core_tests"), **kw)

class CoreTests(unittest.TestCase):
    def test_repair_succeeds(self):
        self.assertEqual(run("truncated")["severity"], 3)

    def test_step_limit_quarantines(self):
        with self.assertRaises(RepairFailed) as ctx:
            run("stubborn")
        self.assertEqual(len(ctx.exception.quarantined), 4)

    def test_budget_rejected(self):
        with self.assertRaises(BudgetExceeded):
            run("clean", budget=1)

    def test_timeout_fires(self):
        with self.assertRaises(TransientError):
            with_timeout(lambda: time.sleep(0.3), 0.05)

    def test_retry_then_success(self):
        calls = []
        def flaky():
            calls.append(1)
            if len(calls) < 3:
                raise TransientError("503")
            return "ok"
        self.assertEqual(call_with_retry(flaky, Tracer("core_tests"), base_delay=0.01), "ok")

if __name__ == "__main__":
    unittest.main()

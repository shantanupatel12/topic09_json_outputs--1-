"""Structured JSONL tracing for every model and tool call."""
import json, time, uuid
from pathlib import Path

TRACE_DIR = Path(__file__).resolve().parents[2] / "traces"

class Tracer:
    def __init__(self, name: str) -> None:
        TRACE_DIR.mkdir(exist_ok=True)
        self.path = TRACE_DIR / f"{name}.jsonl"
        self.run_id = uuid.uuid4().hex[:8]
        self.events: list[dict] = []

    def log(self, event: str, **data: object) -> None:
        row = {"ts": round(time.time(), 3), "run": self.run_id, "event": event, **data}
        self.events.append(row)
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, default=str) + "\n")

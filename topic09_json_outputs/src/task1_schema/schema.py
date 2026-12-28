"""Task 1: the Pydantic model is the single source of truth."""
import json
from pathlib import Path
from pydantic import BaseModel, ConfigDict, Field

class Ticket(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    title: str = Field(min_length=1, max_length=120)
    severity: int = Field(ge=1, le=5)
    tags: list[str]

def ticket_schema() -> dict:
    return Ticket.model_json_schema()

if __name__ == "__main__":
    out = Path("outputs/ticket.schema.json")
    out.write_text(json.dumps(ticket_schema(), indent=2))
    print(out.read_text())

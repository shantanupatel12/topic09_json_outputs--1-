"""Task 4: reject silent coercions ("5" vs 5) and log them."""
from pydantic import ValidationError
from src.common.loop import InvalidOutput
from src.common.trace import Tracer
from src.task1_schema.schema import Ticket

COERCIBLE = {"int_type", "string_type", "list_type", "bool_type", "float_type"}

def make_validator(tracer: Tracer):
    def validate(raw: str) -> Ticket:
        try:
            return Ticket.model_validate_json(raw, strict=True)
        except ValidationError as e:
            errors = e.errors(include_url=False)
            for err in errors:
                if err["type"] in COERCIBLE:
                    tracer.log("coercion_rejected",
                               field=".".join(map(str, err["loc"])),
                               got=type(err["input"]).__name__,
                               value=repr(err["input"])[:80], rule=err["type"])
            summary = "; ".join(f"{'.'.join(map(str, x['loc']))}: {x['msg']}" for x in errors)
            raise InvalidOutput(summary) from e
    return validate

if __name__ == "__main__":
    tracer = Tracer("task4_coercion")
    for raw in ('{"title":"a","severity":5,"tags":[]}',
                '{"title":"a","severity":"5","tags":[]}'):
        try:
            print("ACCEPTED", make_validator(tracer)(raw))
        except InvalidOutput as e:
            print("REJECTED", raw, "->", e)
    for row in tracer.events:
        print(row)

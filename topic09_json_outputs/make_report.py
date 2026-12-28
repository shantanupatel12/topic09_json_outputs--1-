"""Build the PDF report from whatever evidence exists in outputs/."""
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, Preformatted, SimpleDocTemplate, Table, TableStyle

S = getSampleStyleSheet()
story: list = []
def h(t): story.append(Paragraph(t, S["Heading2"]))
def p(t): story.append(Paragraph(t, S["BodyText"]))
def table(rows, widths):
    cells = [[Paragraph(escape(c), S["BodyText"]) for c in r] for r in rows]
    story.append(Table(cells, colWidths=widths, repeatRows=1, style=TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dbe7f5")),
        ("VALIGN", (0, 0), (-1, -1), "TOP")])))
def evidence(title, name, limit=28):
    h(title)
    f = Path("outputs") / name
    if not f.exists():
        p("<b>Not yet run.</b> Run ./run_all.sh to capture this output and rebuild the report.")
        return
    lines = f.read_text(errors="replace").splitlines()
    cut = [l[i:i + 92] for l in lines for i in range(0, max(len(l), 1), 92)]
    story.append(Preformatted("\n".join(cut[:limit]), S["Code"]))
    if len(cut) > limit:
        p(f"Excerpt. Full output: outputs/{name}")

full = Path("outputs/pytest.txt").exists()
story.append(Paragraph("Topic 9: Create and Validate JSON Outputs", S["Title"]))
p("Project report")
h("1. Verification status")
p("The full offline run has been captured below." if full else
  "<b>Partial.</b> The standard-library loop, guardrail tests and guardrail demo were executed. "
  "Code that depends on Pydantic (tasks 1, 2, 4, 5, the stretch task) has been compile-checked "
  "only, not executed. No live model call has been made.")
p("Offline runs use a simulated model with injected faults. They test the pipeline, not the "
  "quality of any real model. Live figures need the --live flag and an API key.")
h("2. Architecture")
p("Pydantic Ticket model, then derived JSON Schema, then strict response_format, then budget "
  "check, then model call with timeout and backoff, then strict validation. A valid object is "
  "returned. An invalid one is logged, quarantined and sent back for repair, up to 3 retries "
  "after the first attempt. After that RepairFailed is raised.")
h("3. Tasks")
table([["Task", "Implementation", "Success / failure test"],
 ["1 Schema first", "task1_schema/schema.py", "schema fields / severity 6 rejected"],
 ["2 Structured output", "task2_structured/structured.py", "valid ticket / non-JSON raises"],
 ["3 Repair loop", "common/loop.py, task3_repair", "missing fields repaired / step limit"],
 ["4 Type coercion", "task4_coercion/coercion.py", "5 accepted / \"5\" rejected and logged"],
 ["5 Fuzz test", "task5_fuzz/fuzz.py", "rates computed / stubborn cases stay failed"],
 ["Stretch", "stretch_agent/agent.py", "ticket picks action / fallback to human"]], [105, 190, 190])
h("4. Guardrails")
table([["Control", "Implementation", "Log event"],
 ["Step limit", "1 attempt + 3 repairs", "step_limit_reached"],
 ["Timeout", "20 s per call, configurable", "transient_error"],
 ["Retry", "3 attempts, exponential backoff", "backoff"],
 ["Token budget", "Refuse above estimated 4000 input tokens; live output capped at 500", "budget_rejected"],
 ["Validation", "Only validated objects are returned", "quarantined"],
 ["Secrets", "Key read from environment; source scanned", "secret_scan.txt"]], [90, 270, 125])
h("5. Design decisions")
p("The raw Pydantic schema is not enough for strict mode: objects must set additionalProperties "
  "to false and list every property as required. strict_schema() does this and leaves string "
  "length limits to Pydantic. The starter code is also extended to keep the failed assistant "
  "reply in the history, so the model can see what it is correcting.")
h("6. Evidence")
evidence("Core tests (unittest)", "core_tests.txt")
evidence("Guardrail logs", "guardrail_demo.txt", 30)
evidence("Secret scan", "secret_scan.txt")
evidence("Full pytest run", "pytest.txt")
for title, name in [("Task 1 schema", "task1_schema.txt"), ("Task 2 structured output", "task2_structured.txt"),
                    ("Task 3 repair loop", "task3_repair.txt"), ("Task 4 coercion", "task4_coercion.txt"),
                    ("Task 5 fuzz rates (simulated)", "task5_fuzz.txt"), ("Stretch agent", "stretch_agent.txt")]:
    evidence(title, name, 22)
h("7. Reflection")
for para in [
 "The main lesson in this design is that asking for JSON and trusting JSON are different things. "
 "Strict structured output constrains what a supporting model can generate, but the caller still "
 "has to handle refusals, truncated replies, unsupported schema keywords and rules the service "
 "does not enforce. For that reason the Pydantic model remains the final gate, and every path "
 "either returns a validated object or raises an error.",
 "Keeping one model as the source of truth avoids drift between the schema sent to the model and "
 "the checks applied afterwards. The small strict_schema transform is the only difference, and it "
 "is explicit and testable.",
 "Strict type checking was chosen over convenient coercion. Accepting the string 5 as an integer "
 "looks harmless, yet it hides a contract violation that another consumer may not tolerate. "
 "Logging the field, received type and value makes such failures visible and countable.",
 "The repair loop is bounded. Feeding the error back can fix a missing field or wrong type, but a "
 "model that keeps failing should not consume time and money indefinitely. Invalid replies are "
 "quarantined for inspection instead of being passed on.",
 "There are clear limits. The simulated model repairs every fault except the stubborn one by "
 "design, so its before and after rates say nothing about real models. The token count is an "
 "estimate. The thread timeout stops waiting but cannot kill a running function, so live calls "
 "also set the client timeout. The stretch agent is a minimal loop, not the Topic 1 code.",
 "Next steps are running the fuzz test against a live model, recording latency and cost, using an "
 "exact tokenizer, and adding a dashboard over the trace files before deployment."]:
    p(para)
h("8. Before submission")
p("Run ./run_all.sh, run the live commands, commit task by task, paste pytest output into the "
  "README, push to a public GitHub repository and record the demo video.")
SimpleDocTemplate("Topic9_Project_Report.pdf", pagesize=A4, leftMargin=55, rightMargin=55).build(story)
print("report written")

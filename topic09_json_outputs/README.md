# Topic 9: Create and Validate JSON Outputs

## Setup
    python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
    pip install -r requirements.txt

## Run everything offline (Git Bash on Windows)
    ./run_all.sh

## Run one task
    python -m src.task1_schema.schema
    python -m src.task2_structured.structured [--live]
    python -m src.task3_repair.repair
    python -m src.task4_coercion.coercion
    python -m src.task5_fuzz.fuzz [--live]
    python -m src.stretch_agent.agent
`--live` needs `OPENAI_API_KEY` in the environment (optional `MODEL_ID`).

## pytest output
Paste `outputs/pytest.txt` here after running.

## Reflection
See the reflection section in the PDF report (copy it here before submitting).

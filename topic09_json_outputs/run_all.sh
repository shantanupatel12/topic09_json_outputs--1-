#!/usr/bin/env bash
# Offline run: produces all evidence, then rebuilds the PDF. No API key needed.
set -euo pipefail
python -m pytest -q 2>&1 | tee outputs/pytest.txt
for m in task1_schema.schema task2_structured.structured task3_repair.repair \
         task4_coercion.coercion task5_fuzz.fuzz stretch_agent.agent guardrail_demo; do
  python -m "src.$m" 2>&1 | tee "outputs/${m%%.*}.txt"
done
grep -rnE "sk-[A-Za-z0-9_-]{20,}" src tests > outputs/secret_scan.txt || echo "no keys found" > outputs/secret_scan.txt
python make_report.py

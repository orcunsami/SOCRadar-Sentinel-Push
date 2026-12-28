"""Prove reinserting the 4000-unit AlarmText cap fails the table contract."""
import json
import os
from pathlib import Path
import subprocess
import sys

from mutation_isolation import disposable_repo, write_mutant


source_root = Path(__file__).resolve().parents[1]
with disposable_repo(source_root) as root:
    path = root / "azuredeploy.json"
    template = json.loads(path.read_text(encoding="utf-8"))
    dcr = next(r for r in template["resources"] if r.get("type") == "Microsoft.Insights/dataCollectionRules")
    original = dcr["properties"]["dataFlows"][0]["transformKql"]
    marker = "TimeGenerated = now(), "
    if original.count(marker) != 1:
        raise SystemExit("Mutation anchor missing or ambiguous")
    dcr["properties"]["dataFlows"][0]["transformKql"] = original.replace(
        marker, marker + "AlarmText = substring(AlarmText, 0, 4000), ", 1
    )
    write_mutant(path, json.dumps(template, ensure_ascii=False, indent=2) + "\n")
    result = subprocess.run(
        [sys.executable, str(root / "tests/test_alarm_text.py")],
        capture_output=True,
        text=True,
        timeout=60,
        env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"),
    )
    print(result.stdout, end="")
    print(result.stderr, end="")
    if (result.returncode == 0
            or "FAIL: test_table_transform_preserves_the_source_field" not in result.stderr
            or "ALARM_TEXT:table-limit" not in result.stderr):
        raise SystemExit("Mutation survived or failed for the wrong reason")
    print("mutation FAIL: test_table_transform_preserves_the_source_field (ALARM_TEXT:table-limit)")
    print("caught 4000-unit AlarmText truncation mutation")

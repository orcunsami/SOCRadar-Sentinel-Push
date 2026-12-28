"""Keep AlarmText unchanged at the Logs Ingestion table boundary."""
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class AlarmTextTests(unittest.TestCase):
    def test_table_transform_preserves_the_source_field(self):
        template = json.loads((ROOT / "azuredeploy.json").read_text(encoding="utf-8"))
        dcr = next(r for r in template["resources"] if r.get("type") == "Microsoft.Insights/dataCollectionRules")
        transform = dcr["properties"]["dataFlows"][0]["transformKql"]
        self.assertEqual(
            transform,
            "source | extend TimeGenerated = now(), Severity = toupper(Severity), Status = toupper(Status)",
            "ALARM_TEXT:table-limit or unexpected transform mutation",
        )


if __name__ == "__main__":
    unittest.main()

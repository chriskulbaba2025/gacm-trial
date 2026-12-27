"""The maintenance gate requires a versioned work branch. The schema must accept it."""
import copy
import json
from pathlib import Path
import unittest

import jsonschema

ROOT = Path(__file__).resolve().parents[1]


class MaintenanceIdentity(unittest.TestCase):
    def test_source_contract(self):
        schema = json.loads((ROOT / "schemas/gacm-tranche.schema.json").read_text(encoding="utf-8"))
        for name in ("MA-13", "MA-15", "MA-16", "MA-17"):
            spec = json.loads((ROOT / f"tranches/{name}.json").read_text(encoding="utf-8"))
            with self.subTest(name=name):
                jsonschema.validate(spec, schema)
                for invalid in (None, {}, {"version": 1}, {"version": 2, "work_branch": "gacm/x"},
                                {"version": 1, "work_branch": "main"}, {"version": 1, "work_branch": "gacm/"},
                                {"version": 1, "work_branch": "gacm/x", "bypass": True}):
                    bad = copy.deepcopy(spec)
                    bad["source_contract"] = invalid
                    with self.assertRaises(jsonschema.ValidationError):
                        jsonschema.validate(bad, schema)

    def test_review_scope(self):
        charter = (ROOT / "CHARTER.md").read_text(encoding="utf-8")
        self.assertIn("freeze the independent Sol Medium reviewer separately", charter)
        self.assertIn("Existing grants keep their original rules", charter)
        self.assertIn("exact owner signatures for high-risk actions, even at zero spend", charter)
        self.assertIn("Require standing authority for routine work", charter)
        self.assertIn("Every review actually attempted consumes a review slot, including an infrastructure HOLD", charter)
        self.assertIn("Honor any explicitly owner-selected model and reasoning level", charter)
        self.assertIn("up to US$0.25 of metering movement", charter)
        self.assertIn("Verify the aggregate budget separately", charter)

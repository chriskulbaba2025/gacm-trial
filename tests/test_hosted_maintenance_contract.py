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
        for name in ("MA-13", "MA-15"):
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

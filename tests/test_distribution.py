import unittest
from importlib.resources import files
import json


class DistributionTests(unittest.TestCase):
    def test_schema_is_available_as_package_resource(self):
        resource = files("furcon_audit").joinpath("schemas", "report.schema.json")
        self.assertTrue(resource.is_file())
        schema = json.loads(resource.read_text(encoding="utf-8"))
        self.assertEqual(schema["$id"],
                         "https://hanzet22.github.io/furcon-compliance-audit/schemas/report.v2.schema.json")


if __name__ == "__main__":
    unittest.main()

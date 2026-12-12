from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).parents[1]))
import traceability_service as service

class TraceabilityContractTests(unittest.TestCase):
    def test_fr_functions_exist(self):
        names = ['store_artifact', 'record_artifact_version', 'create_trace_link',
                 'validate_trace_link', 'store_trace_evidence',
                 'assign_stakeholder_to_requirement', 'maintain_traceability_rule',
                 'get_artifacts_by_type', 'update_artifact_description',
                 'generate_traceability_report', 'build_graphical_trace',
                 'store_stakeholder', 'store_artifact_subtype']
        for name in names:
            self.assertTrue(hasattr(service, name), name)

    def test_schema_has_19_tables(self):
        text=(Path(__file__).parents[1] / 'schema.sql').read_text()
        self.assertEqual(19, text.count('CREATE TABLE'))
        self.assertIn('FOREIGN KEY', text)
        self.assertIn('CHECK', text)


if __name__ == '__main__':
    unittest.main()

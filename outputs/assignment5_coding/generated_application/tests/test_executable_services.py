from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).parents[1]))
import traceability_service as service

class FakeRepository:
    def __init__(self): self.calls=[]
    def execute(self, op, payload): self.calls.append((op,payload)); return {"operation":op,"ok":True}

class ExecutableServiceTests(unittest.TestCase):
    def test_all_thirteen_operations_dispatch(self):
        repo=FakeRepository(); ts={"year":2026,"month":10,"day":20}
        cases=[(service.store_artifact,{"artifact_id":"A","name":"n","location_uri":"u","artifact_type_id":1}),(service.record_artifact_version,{"version_id":"V","artifact_id":"A","created_by_stakeholder_id":"S","timestamp":ts}),(service.create_trace_link,{"link_id":"L","source_artifact_id":"A","target_artifact_id":"B","link_kind_id":1,"trace_status_id":1}),(service.validate_trace_link,{"rule_id":"R","source_artifact_id":"A","target_artifact_id":"B","link_kind_id":1}),(service.store_trace_evidence,{"evidence_id":"E","trace_link_id":"L","created_by_stakeholder_id":"S","timestamp":ts}),(service.assign_stakeholder_to_requirement,{"req_artifact_id":"A","stakeholder_id":"S"}),(service.maintain_traceability_rule,{"rule_id":"R","allowed_link_kind_ids":[1],"allowed_artifact_type_ids":[1]}),(service.get_artifacts_by_type,{"artifact_type_id":1}),(service.update_artifact_description,{"artifact_id":"A","description":"d"}),(service.generate_traceability_report,{}),(service.build_graphical_trace,{}),(service.store_stakeholder,{"stakeholder_id":"S","name":"Name"}),(service.store_artifact_subtype,{"artifact_id":"A","subtype":"requirement"})]
        for fn,payload in cases: self.assertTrue(fn(repo,payload)["ok"])
        self.assertEqual(13,len(repo.calls))

if __name__ == '__main__': unittest.main()

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1]))

from domain import (
    Artifact, CodeArtifact, DocumentArtifact, HardwareArtifact, ModelArtifact,
    RequirementArtifact, Stakeholder, StructuredTimestamp, TestArtifact,
    TraceEvidence, TraceabilityLink, TraceabilityRule, Version,
)


class ClassDiagramAlignmentTests(unittest.TestCase):
    def test_all_thirteen_class_ids_have_concrete_classes(self):
        classes = [StructuredTimestamp, Stakeholder, Artifact, Version,
                   TraceabilityLink, TraceEvidence, TraceabilityRule,
                   RequirementArtifact, ModelArtifact, CodeArtifact,
                   TestArtifact, HardwareArtifact, DocumentArtifact]
        self.assertEqual(13, len(classes))
        self.assertEqual(13, len({cls.__name__ for cls in classes}))

    def test_six_subtypes_inherit_artifact(self):
        for subtype in [RequirementArtifact, ModelArtifact, CodeArtifact,
                        TestArtifact, HardwareArtifact, DocumentArtifact]:
            self.assertTrue(issubclass(subtype, Artifact))

    def test_uml_operations_belong_to_declared_classes(self):
        expected = {
            StructuredTimestamp: ["isValid"], Stakeholder: ["assignToRequirement"],
            Artifact: ["updateDescription", "addVersion"], Version: ["recordChange"],
            TraceabilityLink: ["validate", "updateStatus"],
            TraceEvidence: ["capture"],
            TraceabilityRule: ["isLinkValid", "allowsLinkKind", "allowsArtifactType"],
        }
        for cls, methods in expected.items():
            for method in methods:
                self.assertIn(method, cls.__dict__, f"{method} must belong to {cls.__name__}")

    def test_timestamp_and_artifact_rules_execute(self):
        self.assertTrue(StructuredTimestamp(2026, 10, 28, 9, 30).isValid())
        self.assertFalse(StructuredTimestamp(2026, 2, 30).isValid())
        artifact = Artifact("A-1", "Design", "urn:a1")
        self.assertTrue(artifact.updateDescription("approved design"))
        version = Version("V-1")
        version.recordChange("initial", StructuredTimestamp(2026, 10, 28), "S-1")
        self.assertTrue(artifact.addVersion(version))
        self.assertEqual("V-1", artifact.versions[0].versionId)


if __name__ == "__main__":
    unittest.main()

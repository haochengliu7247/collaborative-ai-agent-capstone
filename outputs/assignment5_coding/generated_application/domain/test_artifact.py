"""CL-011 TestArtifact."""
from dataclasses import dataclass

from .artifact import Artifact
from .enums import ArtifactType


@dataclass(slots=True)
class TestArtifact(Artifact):
    testType: str | None = None

    def __post_init__(self) -> None:
        Artifact.__post_init__(self)
        self.artifactType = ArtifactType.TEST_CASE

    def subtype_record(self) -> dict:
        return {"artifact_id": self.artifactId, "subtype": "test",
                "test_type": self.testType}

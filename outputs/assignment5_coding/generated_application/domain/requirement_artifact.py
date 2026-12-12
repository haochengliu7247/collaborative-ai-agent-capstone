"""CL-008 RequirementArtifact."""
from dataclasses import dataclass

from .artifact import Artifact
from .enums import ArtifactType


@dataclass(slots=True)
class RequirementArtifact(Artifact):
    priority: str | None = None

    def __post_init__(self) -> None:
        Artifact.__post_init__(self)
        self.artifactType = ArtifactType.REQUIREMENT_SPEC

    def subtype_record(self) -> dict:
        return {"artifact_id": self.artifactId, "subtype": "requirement",
                "priority": self.priority}

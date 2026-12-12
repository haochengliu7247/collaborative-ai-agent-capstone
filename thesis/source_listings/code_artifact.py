"""CL-010 CodeArtifact."""
from dataclasses import dataclass

from .artifact import Artifact
from .enums import ArtifactType


@dataclass(slots=True)
class CodeArtifact(Artifact):
    language: str | None = None

    def __post_init__(self) -> None:
        Artifact.__post_init__(self)
        self.artifactType = ArtifactType.SOURCE_CODE

    def subtype_record(self) -> dict:
        return {"artifact_id": self.artifactId, "subtype": "code",
                "language": self.language}

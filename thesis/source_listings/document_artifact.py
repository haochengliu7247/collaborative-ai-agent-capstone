"""CL-013 DocumentArtifact."""
from dataclasses import dataclass

from .artifact import Artifact
from .enums import ArtifactType


@dataclass(slots=True)
class DocumentArtifact(Artifact):
    fileFormat: str | None = None

    def __post_init__(self) -> None:
        Artifact.__post_init__(self)
        self.artifactType = ArtifactType.DOCUMENT

    def subtype_record(self) -> dict:
        return {"artifact_id": self.artifactId, "subtype": "document",
                "file_format": self.fileFormat}

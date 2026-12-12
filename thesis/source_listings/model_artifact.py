"""CL-009 ModelArtifact."""
from dataclasses import dataclass

from .artifact import Artifact
from .enums import ArtifactType


@dataclass(slots=True)
class ModelArtifact(Artifact):
    modelingTool: str | None = None

    def __post_init__(self) -> None:
        Artifact.__post_init__(self)
        self.artifactType = ArtifactType.ARCHITECTURE_MODEL

    def subtype_record(self) -> dict:
        return {"artifact_id": self.artifactId, "subtype": "model",
                "modeling_tool": self.modelingTool}

"""CL-012 HardwareArtifact.

The UML child ``name`` is resolved as the inherited Artifact.name property, so
the implementation does not create a second in-memory field with the same name.
"""
from dataclasses import dataclass

from .artifact import Artifact
from .enums import ArtifactType


@dataclass(slots=True)
class HardwareArtifact(Artifact):
    partNumber: str | None = None

    def __post_init__(self) -> None:
        Artifact.__post_init__(self)
        self.artifactType = ArtifactType.HARDWARE_SPEC

    def subtype_record(self) -> dict:
        return {"artifact_id": self.artifactId, "subtype": "hardware",
                "name": self.name, "part_number": self.partNumber}

"""CL-003 Artifact base class."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from .enums import ArtifactType
from .errors import DomainValidationError

if TYPE_CHECKING:
    from .version import Version


@dataclass(slots=True)
class Artifact:
    artifactId: str
    name: str
    locationURI: str
    description: str | None = None
    artifactType: ArtifactType | None = None
    versions: list["Version"] = field(default_factory=list, repr=False)

    def __post_init__(self) -> None:
        if not self.artifactId.strip() or not self.name.strip() or not self.locationURI.strip():
            raise DomainValidationError("artifactId, name and locationURI are required")

    def updateDescription(self, newDescription: str) -> bool:
        """CL-003 operation used by UC-001 / FR-09."""
        if not isinstance(newDescription, str) or not newDescription.strip():
            raise DomainValidationError("description must contain text")
        self.description = newDescription.strip()
        return True

    def addVersion(self, version: "Version") -> bool:
        """CL-003 operation used by UC-004 / FR-02."""
        from .version import Version
        if not isinstance(version, Version):
            raise DomainValidationError("version must be a Version")
        if any(existing.versionId == version.versionId for existing in self.versions):
            raise DomainValidationError("duplicate versionId for artifact")
        self.versions.append(version)
        return True

    def to_record(self, artifact_type_id: int) -> dict:
        return {"artifact_id": self.artifactId, "name": self.name,
                "location_uri": self.locationURI, "description": self.description,
                "artifact_type_id": artifact_type_id}

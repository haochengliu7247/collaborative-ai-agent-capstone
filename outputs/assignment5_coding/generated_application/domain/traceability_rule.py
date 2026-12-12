"""CL-007 TraceabilityRule."""
from dataclasses import dataclass, field

from .artifact import Artifact
from .enums import ArtifactType, TraceLinkKind
from .errors import DomainValidationError


@dataclass(slots=True)
class TraceabilityRule:
    ruleId: str
    permittedLinkKinds: set[TraceLinkKind] = field(default_factory=set)
    permittedArtifactTypes: set[ArtifactType] = field(default_factory=set)
    description: str | None = None

    def __post_init__(self) -> None:
        if not self.ruleId.strip():
            raise DomainValidationError("ruleId is required")

    def allowsLinkKind(self, kind: TraceLinkKind) -> bool:
        return kind in self.permittedLinkKinds

    def allowsArtifactType(self, artifact_type: ArtifactType) -> bool:
        return artifact_type in self.permittedArtifactTypes

    def isLinkValid(self, source: Artifact, target: Artifact,
                    kind: TraceLinkKind) -> bool:
        if source.artifactId == target.artifactId:
            return False
        if source.artifactType is None or target.artifactType is None:
            return False
        return (self.allowsLinkKind(kind)
                and self.allowsArtifactType(source.artifactType)
                and self.allowsArtifactType(target.artifactType))

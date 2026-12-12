"""CL-005 TraceabilityLink."""
from dataclasses import dataclass

from .artifact import Artifact
from .enums import TraceLinkKind, TraceStatus
from .errors import DomainStateError, DomainValidationError
from .traceability_rule import TraceabilityRule


@dataclass(slots=True)
class TraceabilityLink:
    linkId: str
    kind: TraceLinkKind
    status: TraceStatus = TraceStatus.PROPOSED
    sourceArtifactId: str | None = None
    targetArtifactId: str | None = None

    def __post_init__(self) -> None:
        if not self.linkId.strip():
            raise DomainValidationError("linkId is required")

    def validate(self, rule: TraceabilityRule, source: Artifact,
                 target: Artifact) -> bool:
        """CL-005 operation used by UC-008; delegates eligibility to CL-007."""
        self.sourceArtifactId = source.artifactId
        self.targetArtifactId = target.artifactId
        valid = rule.isLinkValid(source, target, self.kind)
        self.status = TraceStatus.VALID if valid else TraceStatus.BROKEN
        return valid

    def updateStatus(self, newStatus: TraceStatus) -> bool:
        allowed = {
            TraceStatus.PROPOSED: {TraceStatus.VALID, TraceStatus.BROKEN, TraceStatus.OBSOLETE},
            TraceStatus.VALID: {TraceStatus.BROKEN, TraceStatus.OBSOLETE},
            TraceStatus.BROKEN: {TraceStatus.VALID, TraceStatus.OBSOLETE},
            TraceStatus.OBSOLETE: set(),
        }
        if newStatus not in allowed[self.status]:
            raise DomainStateError(f"cannot change {self.status} to {newStatus}")
        self.status = newStatus
        return True

    def to_record(self, link_kind_id: int, trace_status_id: int) -> dict:
        if not self.sourceArtifactId or not self.targetArtifactId:
            raise DomainValidationError("source and target must be assigned")
        return {"link_id": self.linkId, "source_artifact_id": self.sourceArtifactId,
                "target_artifact_id": self.targetArtifactId,
                "link_kind_id": link_kind_id, "trace_status_id": trace_status_id}

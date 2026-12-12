"""CL-006 TraceEvidence."""
from dataclasses import dataclass

from .errors import DomainValidationError
from .structured_timestamp import StructuredTimestamp
from .traceability_link import TraceabilityLink


@dataclass(slots=True)
class TraceEvidence:
    evidenceId: str
    rationale: str
    notes: str | None = None
    linkId: str | None = None
    recordedAt: StructuredTimestamp | None = None
    createdByStakeholderId: str | None = None

    def __post_init__(self) -> None:
        if not self.evidenceId.strip() or not self.rationale.strip():
            raise DomainValidationError("evidenceId and rationale are required")

    def capture(self, link: TraceabilityLink, rationale: str, notes: str | None,
                recordedAt: StructuredTimestamp,
                createdByStakeholderId: str) -> bool:
        """CL-006 operation used by UC-006 / FR-05."""
        if not rationale.strip() or not createdByStakeholderId.strip():
            raise DomainValidationError("rationale and creator are required")
        recordedAt.validate()
        self.linkId = link.linkId
        self.rationale = rationale.strip()
        self.notes = notes
        self.recordedAt = recordedAt
        self.createdByStakeholderId = createdByStakeholderId
        return True

    def to_record(self) -> dict:
        if self.linkId is None or self.recordedAt is None or self.createdByStakeholderId is None:
            raise DomainValidationError("capture must be called before persistence")
        return {"evidence_id": self.evidenceId, "trace_link_id": self.linkId,
                "rationale": self.rationale, "notes": self.notes,
                "timestamp": self.recordedAt.to_record(),
                "created_by_stakeholder_id": self.createdByStakeholderId}

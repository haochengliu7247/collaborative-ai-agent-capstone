"""CL-004 Version."""
from dataclasses import dataclass

from .errors import DomainValidationError
from .structured_timestamp import StructuredTimestamp


@dataclass(slots=True)
class Version:
    versionId: str
    changeComment: str | None = None
    createdAt: StructuredTimestamp | None = None
    createdByStakeholderId: str | None = None

    def __post_init__(self) -> None:
        if not self.versionId.strip():
            raise DomainValidationError("versionId is required")

    def recordChange(self, changeComment: str, createdAt: StructuredTimestamp,
                     createdByStakeholderId: str) -> bool:
        """CL-004 operation: capture the version audit facts."""
        if not changeComment.strip() or not createdByStakeholderId.strip():
            raise DomainValidationError("change comment and creator are required")
        createdAt.validate()
        self.changeComment = changeComment.strip()
        self.createdAt = createdAt
        self.createdByStakeholderId = createdByStakeholderId
        return True

    def to_record(self, artifact_id: str) -> dict:
        if self.createdAt is None or self.createdByStakeholderId is None:
            raise DomainValidationError("recordChange must be called before persistence")
        return {"version_id": self.versionId, "artifact_id": artifact_id,
                "change_comment": self.changeComment,
                "created_by_stakeholder_id": self.createdByStakeholderId,
                "timestamp": self.createdAt.to_record()}

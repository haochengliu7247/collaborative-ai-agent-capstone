"""CL-002 Stakeholder."""
from dataclasses import dataclass

from .errors import DomainValidationError


@dataclass(slots=True)
class Stakeholder:
    stakeholderId: str
    name: str
    title: str | None = None
    role: str | None = None
    affiliation: str | None = None
    contactId: str | None = None

    def __post_init__(self) -> None:
        if not self.stakeholderId.strip() or not self.name.strip():
            raise DomainValidationError("stakeholderId and name are required")

    def assignToRequirement(self, requirement: "RequirementArtifact") -> dict:
        """CL-002 operation used by UC-002; return the ownership association."""
        from .requirement_artifact import RequirementArtifact
        if not isinstance(requirement, RequirementArtifact):
            raise DomainValidationError("assignment target must be a RequirementArtifact")
        return {"req_artifact_id": requirement.artifactId,
                "stakeholder_id": self.stakeholderId}

    def to_record(self) -> dict:
        return {"stakeholder_id": self.stakeholderId, "name": self.name,
                "title": self.title, "role": self.role,
                "affiliation": self.affiliation, "contact_id": self.contactId}

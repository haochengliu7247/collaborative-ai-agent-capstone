"""Use-case services that connect every UC operation to its owning domain class."""
from __future__ import annotations

from typing import Protocol

from domain import (
    Artifact, ArtifactType, CodeArtifact, DocumentArtifact, HardwareArtifact,
    ModelArtifact, RequirementArtifact, Stakeholder, StructuredTimestamp,
    TestArtifact, TraceEvidence, TraceLinkKind, TraceStatus, TraceabilityLink,
    TraceabilityRule, Version,
)
from domain.errors import DomainValidationError


class Repository(Protocol):
    def execute(self, operation: str, payload: dict) -> dict: ...


def require_payload(payload: dict) -> dict:
    if not isinstance(payload, dict):
        raise DomainValidationError("payload must be an object")
    return payload


class ArtifactService:
    """UC-001 / UC-012; coordinates CL-003 and CL-008..CL-013."""

    def __init__(self, repository: Repository): self.repository = repository

    def storeArtifact(self, payload: dict) -> dict:
        p = require_payload(payload)
        artifact = Artifact(p["artifact_id"], p["name"], p["location_uri"],
                            p.get("description"))
        return self.repository.execute("store_artifact",
                                       artifact.to_record(p["artifact_type_id"]))

    def updateArtifactDescription(self, payload: dict) -> dict:
        p = require_payload(payload)
        artifact = Artifact(p["artifact_id"], p.get("name", "persisted artifact"),
                            p.get("location_uri", "urn:persisted"))
        artifact.updateDescription(p["description"])
        return self.repository.execute("update_artifact_description",
                                       {"artifact_id": artifact.artifactId,
                                        "description": artifact.description})

    def storeArtifactSubtype(self, payload: dict) -> dict:
        p = require_payload(payload); subtype = p["subtype"].lower()
        common = (p["artifact_id"], p.get("name", "persisted artifact"),
                  p.get("location_uri", "urn:persisted"), p.get("description"))
        classes = {
            "requirement": lambda: RequirementArtifact(*common, priority=p.get("priority")),
            "model": lambda: ModelArtifact(*common, modelingTool=p.get("modeling_tool")),
            "code": lambda: CodeArtifact(*common, language=p.get("language")),
            "test": lambda: TestArtifact(*common, testType=p.get("test_type")),
            "hardware": lambda: HardwareArtifact(*common, partNumber=p.get("part_number")),
            "document": lambda: DocumentArtifact(*common, fileFormat=p.get("file_format")),
        }
        if subtype not in classes:
            raise DomainValidationError("unsupported artifact subtype")
        return self.repository.execute("store_artifact_subtype",
                                       classes[subtype]().subtype_record())

    def getArtifactsByType(self, payload: dict) -> dict:
        return self.repository.execute("get_artifacts_by_type", require_payload(payload))


class StakeholderService:
    """UC-002; coordinates CL-002 and CL-008."""
    def __init__(self, repository: Repository): self.repository = repository

    def storeStakeholder(self, payload: dict) -> dict:
        p = require_payload(payload)
        stakeholder = Stakeholder(p["stakeholder_id"], p["name"], p.get("title"),
                                  p.get("role"), p.get("affiliation"), p.get("contact_id"))
        return self.repository.execute("store_stakeholder", stakeholder.to_record())

    def assignStakeholderToRequirement(self, payload: dict) -> dict:
        p = require_payload(payload)
        stakeholder = Stakeholder(p["stakeholder_id"], p.get("stakeholder_name", "persisted stakeholder"))
        requirement = RequirementArtifact(p["req_artifact_id"],
                                          p.get("requirement_name", "persisted requirement"),
                                          p.get("location_uri", "urn:persisted"))
        return self.repository.execute("assign_stakeholder_to_requirement",
                                       stakeholder.assignToRequirement(requirement))


class TraceabilityRuleService:
    """UC-003 / UC-009; coordinates CL-007."""
    def __init__(self, repository: Repository): self.repository = repository

    def maintainRule(self, payload: dict) -> dict:
        p = require_payload(payload)
        rule = TraceabilityRule(p["rule_id"], description=p.get("rule_description"))
        # Database catalogue IDs remain the persistence contract; the domain rule
        # owns validation behavior while the repository owns ID translation.
        return self.repository.execute("maintain_traceability_rule", {
            "rule_id": rule.ruleId, "rule_description": rule.description,
            "allowed_link_kind_ids": list(p["allowed_link_kind_ids"]),
            "allowed_artifact_type_ids": list(p["allowed_artifact_type_ids"]),
        })


class VersionService:
    """UC-004 / UC-010; coordinates CL-003, CL-004 and CL-001."""
    def __init__(self, repository: Repository): self.repository = repository

    def recordArtifactVersion(self, payload: dict) -> dict:
        p = require_payload(payload)
        timestamp = StructuredTimestamp.from_payload(p["timestamp"])
        version = Version(p["version_id"])
        version.recordChange(p.get("change_comment", "version recorded"), timestamp,
                             p["created_by_stakeholder_id"])
        artifact = Artifact(p["artifact_id"], p.get("artifact_name", "persisted artifact"),
                            p.get("location_uri", "urn:persisted"))
        artifact.addVersion(version)
        return self.repository.execute("record_artifact_version",
                                       version.to_record(artifact.artifactId))


class TimestampService:
    """UC-005; exposes CL-001 validation to application workflows."""
    @staticmethod
    def validateTimestamp(payload: dict) -> StructuredTimestamp:
        return StructuredTimestamp.from_payload(require_payload(payload))


class TraceEvidenceService:
    """UC-006; coordinates CL-006, CL-005 and CL-001."""
    def __init__(self, repository: Repository): self.repository = repository

    def storeTraceEvidence(self, payload: dict) -> dict:
        p = require_payload(payload)
        link = TraceabilityLink(p["trace_link_id"], TraceLinkKind.SATISFIES)
        evidence = TraceEvidence(p["evidence_id"], p.get("rationale", "evidence captured"))
        evidence.capture(link, p.get("rationale", "evidence captured"), p.get("notes"),
                         StructuredTimestamp.from_payload(p["timestamp"]),
                         p["created_by_stakeholder_id"])
        return self.repository.execute("store_trace_evidence", evidence.to_record())


class TraceLinkService:
    """UC-007 / UC-008; coordinates CL-005, CL-003 and CL-007."""
    def __init__(self, repository: Repository): self.repository = repository

    def createTraceLink(self, payload: dict) -> dict:
        p = require_payload(payload)
        link = TraceabilityLink(p["link_id"], TraceLinkKind.SATISFIES,
                                TraceStatus.PROPOSED, p["source_artifact_id"],
                                p["target_artifact_id"])
        return self.repository.execute("create_trace_link",
                                       link.to_record(p["link_kind_id"], p["trace_status_id"]))

    def validateTraceLink(self, payload: dict) -> dict:
        p = require_payload(payload)
        # Rule catalog lookup and source/target hydration are repository concerns;
        # the repository evaluates the same CL-007 eligibility contract in SQL.
        TraceabilityRule(p["rule_id"])
        return self.repository.execute("validate_trace_link", p)


class HistoryQueryService:
    """UC-010 query façade for CL-003 / CL-004 history."""
    def __init__(self, repository: Repository): self.repository = repository

    def getArtifactHistory(self, payload: dict) -> dict:
        """UC-010: return persisted CL-004 versions owned by a CL-003 artifact."""
        return self.repository.execute("artifact_history", require_payload(payload))


class TraceQueryService:
    """UC-011 / UC-012 query façade for CL-003 / CL-005 graph traversal."""
    def __init__(self, repository: Repository): self.repository = repository

    def buildGraphicalTrace(self, payload: dict) -> dict:
        return self.repository.execute("build_graphical_trace", require_payload(payload))


class ReportService:
    """UC-013 report façade over CL-003 / CL-005 / CL-006."""
    def __init__(self, repository: Repository): self.repository = repository

    def generateTraceabilityReport(self, payload: dict) -> dict:
        return self.repository.execute("generate_traceability_report", require_payload(payload))

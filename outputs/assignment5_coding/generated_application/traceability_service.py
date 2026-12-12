"""FR compatibility API backed by class-diagram-aligned domain services.

The functions are retained for Coding/Testing Agent compatibility.  They no
longer contain business logic: every call is routed to an application service,
which constructs and invokes the owning CL-001..CL-013 domain class.
"""
from application.services import (
    ArtifactService, ReportService, StakeholderService, TraceEvidenceService,
    TraceLinkService, TraceQueryService, TraceabilityRuleService, VersionService,
    Repository,
)
from domain.errors import DomainValidationError as ValidationError

def store_artifact(repository: Repository, payload: dict) -> dict:
    """FR-01; UC-001; TB-001, TB-006. store base artifact metadata."""
    # Traceability: FR-01 -> store_artifact -> UC-001 -> TB-001, TB-006
    return ArtifactService(repository).storeArtifact(payload)

def record_artifact_version(repository: Repository, payload: dict) -> dict:
    """FR-02; UC-004, UC-010; TB-004, TB-005, TB-006, TB-013. store a version atomically."""
    # Traceability: FR-02 -> record_artifact_version -> UC-004, UC-010 -> TB-004, TB-005, TB-006, TB-013
    return VersionService(repository).recordArtifactVersion(payload)

def create_trace_link(repository: Repository, payload: dict) -> dict:
    """FR-03; UC-007; TB-002, TB-003, TB-006, TB-014. store a directed trace link."""
    # Traceability: FR-03 -> create_trace_link -> UC-007 -> TB-002, TB-003, TB-006, TB-014
    return TraceLinkService(repository).createTraceLink(payload)

def validate_trace_link(repository: Repository, payload: dict) -> dict:
    """FR-04; UC-008; TB-006, TB-016, TB-017, TB-018. evaluate trace rule eligibility."""
    # Traceability: FR-04 -> validate_trace_link -> UC-008 -> TB-006, TB-016, TB-017, TB-018
    return TraceLinkService(repository).validateTraceLink(payload)

def store_trace_evidence(repository: Repository, payload: dict) -> dict:
    """FR-05; UC-006; TB-004, TB-005, TB-014, TB-015. store trace evidence."""
    # Traceability: FR-05 -> store_trace_evidence -> UC-006 -> TB-004, TB-005, TB-014, TB-015
    return TraceEvidenceService(repository).storeTraceEvidence(payload)

def assign_stakeholder_to_requirement(repository: Repository, payload: dict) -> dict:
    """FR-06; UC-002; TB-004, TB-007, TB-019. associate a requirement and stakeholder."""
    # Traceability: FR-06 -> assign_stakeholder_to_requirement -> UC-002 -> TB-004, TB-007, TB-019
    return StakeholderService(repository).assignStakeholderToRequirement(payload)

def maintain_traceability_rule(repository: Repository, payload: dict) -> dict:
    """FR-07; UC-003, UC-009; TB-016, TB-017, TB-018. maintain a rule and permitted relations."""
    # Traceability: FR-07 -> maintain_traceability_rule -> UC-003, UC-009 -> TB-016, TB-017, TB-018
    return TraceabilityRuleService(repository).maintainRule(payload)

def get_artifacts_by_type(repository: Repository, payload: dict) -> dict:
    """FR-08; UC-012; TB-001, TB-006. retrieve artifacts by type."""
    # Traceability: FR-08 -> get_artifacts_by_type -> UC-012 -> TB-001, TB-006
    return ArtifactService(repository).getArtifactsByType(payload)

def update_artifact_description(repository: Repository, payload: dict) -> dict:
    """FR-09; UC-001; TB-006. update one artifact description."""
    # Traceability: FR-09 -> update_artifact_description -> UC-001 -> TB-006
    return ArtifactService(repository).updateArtifactDescription(payload)

def generate_traceability_report(repository: Repository, payload: dict) -> dict:
    """FR-10; UC-013; TB-006, TB-014, TB-015. aggregate traceability records."""
    # Traceability: FR-10 -> generate_traceability_report -> UC-013 -> TB-006, TB-014, TB-015
    return ReportService(repository).generateTraceabilityReport(payload)

def build_graphical_trace(repository: Repository, payload: dict) -> dict:
    """FR-11; UC-011; TB-006, TB-014. return graph nodes and edges."""
    # Traceability: FR-11 -> build_graphical_trace -> UC-011 -> TB-006, TB-014
    return TraceQueryService(repository).buildGraphicalTrace(payload)

def store_stakeholder(repository: Repository, payload: dict) -> dict:
    """FR-12; UC-002; TB-004. store stakeholder profile data."""
    # Traceability: FR-12 -> store_stakeholder -> UC-002 -> TB-004
    return StakeholderService(repository).storeStakeholder(payload)

def store_artifact_subtype(repository: Repository, payload: dict) -> dict:
    """FR-13; UC-001; TB-007 through TB-012. store subtype-specific attributes."""
    # Traceability: FR-13 -> store_artifact_subtype -> UC-001 -> TB-007 through TB-012
    return ArtifactService(repository).storeArtifactSubtype(payload)

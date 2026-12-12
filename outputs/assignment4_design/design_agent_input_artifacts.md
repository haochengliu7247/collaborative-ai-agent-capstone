===== INPUT ARTIFACTS START =====

[1] REQUIREMENTS (original, preserved with unique IDs)
# Traceability Management System Optimized Requirements

## 1. System Purpose

The system shall manage traceability for safety-critical system artifacts by storing artifact metadata and versions, creating and validating trace links, recording evidence and stakeholders, enforcing traceability rules, and providing reporting and graphical visualization outputs.

## 2. System Boundary

The system includes artifact classification, artifact subtype records, version history, trace-link records and validation, evidence, stakeholder associations, traceability rules, database retrieval, reports, and graphical visualization. Authentication and authorization, cloud deployment, external integrations beyond artifact location URIs, and numerical performance or availability targets are outside the supplied source. The source mentions ontology/RDF import and website input/output, but does not define their field mappings or acceptance behavior.

## 3. Actors and System Components

The supported human actor is the **Systems Engineer**, who supplies and maintains artifact, version, trace-link, evidence, and stakeholder information. The **Traceability Management System (TMS)** stores and validates the information. **Graphic Visualization** and **Reporting System** are TMS-controlled system components/outputs, not human actors.

## 4. Input-Process-Output Function Analysis

| Function | Input | Process | Output | Requirement |
|---|---|---|---|---|
| F-01 Artifact record | Artifact ID, name, URI, description, type | Store base artifact and type reference | Artifact record | FR-01 |
| F-02 Version record | Version fields, timestamp, creator | Store version with artifact, timestamp, and stakeholder references | Version history | FR-02 |
| F-03 Trace link | Source/target IDs, link kind, status | Validate references and store the link | Trace-link record | FR-03 |
| F-04 Link validation | Source and target artifacts | Call `isLinkValid` against permitted rule relationships | Boolean validity result | FR-04 |
| F-05 Evidence | Link ID, rationale, notes, timestamp, creator | Store evidence and its references | Evidence record | FR-05 |
| F-06 Stakeholder assignment | Requirement artifact ID and stakeholder ID | Store junction relationship | Requirement-stakeholder association | FR-06 |
| F-07 Rule definition | Rule ID, allowed kinds and artifact types | Store rule and both junction sets | Rule definition | FR-07 |
| F-08 Type retrieval | Artifact type ID | Filter artifact records | Artifacts of the requested type | FR-08 |
| F-09 Description update | Artifact ID and new description | Update the base artifact record | Updated artifact | FR-09 |
| F-10 Report | Artifact, link, and evidence data | Aggregate traceability data | Traceability report | FR-10 |
| F-11 Visualization | Artifact and link relationships | Render a graphical trace view | Graphical view | FR-11 |
| F-12 Stakeholder record | Stakeholder identity and profile fields | Store stakeholder record | Stakeholder record | FR-12 |
| F-13 Subtype record | Subtype-specific attributes | Store the matching subtype row | Typed artifact details | FR-13 |

## 5. Optimized Functional Requirements

| Requirement ID | Requirement Statement | Source Basis | Status |
|---|---|---|---|
| FR-01 | The system shall store an artifact record containing `artifact_id`, `name`, `location_uri`, `description`, and `artifact_type_id`. | UML `Artifact`; `artifact` | ACTIVE |
| FR-02 | The system shall store an artifact version containing `version_id`, `artifact_id`, `change_comment`, `ts_created_at`, and `created_by_stakeholder_id`. | UML `Version`, `StructuredTimestamp`, `Stakeholder`; `artifact_version` | ACTIVE |
| FR-03 | The system shall store a trace link containing `link_id`, `source_artifact_id`, `target_artifact_id`, `link_kind_id`, and `trace_status_id`. | UML `TraceabilityLink`; `traceability_link` | ACTIVE |
| FR-04 | For a proposed source and target artifact pair, the system shall call `TraceabilityRule.isLinkValid(source: Artifact, target: Artifact)` and return its Boolean validity result using the applicable permitted link kinds and artifact types. | UML `TraceabilityRule.isLinkValid`; rule junctions | ACTIVE |
| FR-05 | The system shall store trace evidence containing `evidence_id`, `trace_link_id`, `rationale`, `notes`, `ts_recorded_at`, and `created_by_stakeholder_id`. | UML `TraceEvidence`, `StructuredTimestamp`, `Stakeholder`; `trace_evidence` | ACTIVE |
| FR-06 | The system shall store each RequirementArtifact–Stakeholder association in `req_stakeholder_junction` using `req_artifact_id` and `stakeholder_id`. | UML association; `req_stakeholder_junction` | ACTIVE |
| FR-07 | The system shall store each traceability rule in `traceability_rule` and store its permitted link kinds and allowed artifact types in the two rule junction tables. | UML `TraceabilityRule`; `traceability_rule`, `rule_allowed_link_kind_junction`, `trace_rule_artifacttype_junction` | ACTIVE |
| FR-08 | The system shall retrieve artifacts filtered by `artifact_type_id`. | UML Artifact–ArtifactType association; `artifact`, `artifact_type` | ACTIVE |
| FR-09 | The system shall update the `description` field of the artifact identified by `artifact_id`. | UML `Artifact.description`; `artifact` | ACTIVE |
| FR-10 | The system shall generate traceability reports from artifact identifiers/names, source and target links, link kind and status, and associated evidence rationale and notes. Exact report formats require stakeholder validation. | Framework Reporting System; artifact, link, and evidence tables | REQUIRES STAKEHOLDER VALIDATION |
| FR-11 | The system shall provide a graphical visualization of artifacts and trace links, including source/target relationships and link information. Exact interaction and layout require stakeholder validation. | Framework Graphic Visualization and component interaction graphic | REQUIRES STAKEHOLDER VALIDATION |
| FR-12 | The system shall store stakeholder records containing `stakeholder_id`, `name`, `title`, `role`, `affiliation`, and `contact_id`. | UML `Stakeholder`; `stakeholder` | ACTIVE |
| FR-13 | The system shall store subtype-specific records for `RequirementArtifact.priority`, `ModelArtifact.modelingTool`, `CodeArtifact.language`, `TestArtifact.testType`, `HardwareArtifact.name` and `partNumber`, and `DocumentArtifact.fileFormat`. | Six UML subtype classes; six subtype tables | ACTIVE |

## 6. Optimized Data / Integrity Requirements

| Requirement ID | Requirement Statement | Source Basis | Status |
|---|---|---|---|
| DIR-01 | Each artifact shall have a unique `artifact_id` primary key. | `artifact.artifact_id` primary key | ACTIVE |
| DIR-02 | Each stakeholder shall have a unique `stakeholder_id` primary key. | `stakeholder.stakeholder_id` primary key | ACTIVE |
| DIR-03 | Each trace link shall have a unique `link_id` primary key. | `traceability_link.link_id` primary key | ACTIVE |
| DIR-04 | `artifact_type.type_name` shall be non-null and unique. | `artifact_type.type_name` constraints | ACTIVE |
| DIR-05 | `trace_link_kind.kind_name` shall be non-null and unique. | `trace_link_kind.kind_name` constraints | ACTIVE |
| DIR-06 | Each `artifact_version` row shall reference an existing `artifact.artifact_id`, `structured_timestamp.ts_id` through `ts_created_at`, and `stakeholder.stakeholder_id` through `created_by_stakeholder_id`. | `artifact_version` foreign keys | ACTIVE |
| DIR-07 | Each `trace_evidence` row shall reference an existing `traceability_link.link_id` through `trace_link_id`, `structured_timestamp.ts_id` through `ts_recorded_at`, and `stakeholder.stakeholder_id` through `created_by_stakeholder_id`. | `trace_evidence` foreign keys | ACTIVE |
| DIR-08 | Rule junction rows shall reference valid `rule_id`, `link_kind_id`, and `artifact_type_id` values and enforce their declared composite keys. | Rule junction table keys and foreign keys | ACTIVE |
| DIR-09 | Each of `artifact_requirement`, `artifact_model`, `artifact_code`, `artifact_test`, `artifact_hardware`, and `artifact_document` shall use `artifact_id` as a primary key and foreign key to `artifact.artifact_id`. | Six subtype table definitions | ACTIVE |
| DIR-10 | A `structured_timestamp` record shall contain `year`, `month`, `day`, `hour`, and `minute`; the source specifies year as four-digit, month 1–12, day 1–31, hour 0–23, and minute 0–59. | UML `StructuredTimestamp`; `structured_timestamp` | ACTIVE |

## 7. Optimized Non-Functional Requirements

| Requirement ID | Requirement Statement | Source Basis | Status |
|---|---|---|---|
| NFR-01 | The system shall preserve the declared primary-key, unique, not-null, and foreign-key integrity constraints across the traceability schema. | Relational schema constraints | ACTIVE |
| NFR-02 | Artifact version creation shall be atomic with its required timestamp and creator references; the transaction boundary and failure behavior require stakeholder validation. | Version associations and `artifact_version` | REQUIRES STAKEHOLDER VALIDATION |
| NFR-03 | Concurrent stakeholder operations shall preserve committed records and schema constraints; concurrency level and acceptance thresholds require stakeholder validation. | Database consistency is derived; no target is specified | REQUIRES STAKEHOLDER VALIDATION |
| NFR-04 | The system shall preserve the audit information represented by artifact versions and trace evidence, including change comments, rationale, notes, timestamps, and responsible stakeholder IDs. | `artifact_version` and `trace_evidence` | ACTIVE |

## 8. Assumptions and Validation Items

- The source-defined enumeration values are loaded into their catalog tables before dependent records are created.
- The complete decision algorithm and invalid-link behavior for `isLinkValid` are not specified and require stakeholder confirmation.
- Report formats, visualization interactions, and acceptance criteria are not specified and require stakeholder confirmation.
- NFR-02 and NFR-03 are derived transaction/concurrency requirements; their boundaries, isolation expectations, and tests require stakeholder confirmation.
- Ontology/RDF import and website input/output are retained as scope questions until field mappings and error behavior are supplied.

## 9. Ambiguities / Model Issues

- `HardwareArtifact.name` is shown in addition to inherited `Artifact.name`; the precedence and storage meaning are unclear.
- The UML source shows the source and target `Artifact`-`TraceabilityLink` ends as many-to-many, while `traceability_link` stores one `source_artifact_id` and one `target_artifact_id` per row. Confirm the intended multiplicities before implementation.
- The `INTERFACE_DEFINITION` enum value has no matching subtype class/table in the supplied model.
- The source does not define whether source and target artifact types are constrained differently for each link kind.
- `StructuredTimestamp` has minute precision but no timezone or second-level semantics.
- Reporting and visualization are named components without detailed formats, interaction behavior, or acceptance tests.

## 10. Requirements Traceability Matrix

| Requirement ID | Requirement Summary | UML Source | Database Source | Status |
|---|---|---|---|---|
| FR-01 | Store base artifact metadata | `Artifact` | `artifact` | ACTIVE |
| FR-02 | Store artifact version with timestamp and creator | `Version`, `StructuredTimestamp`, `Stakeholder` | `artifact_version`, `structured_timestamp`, `stakeholder` | ACTIVE |
| FR-03 | Store source-to-target trace link | `TraceabilityLink` | `traceability_link` | ACTIVE |
| FR-04 | Return Boolean validation for proposed link | `TraceabilityRule.isLinkValid` | rule junction tables | ACTIVE |
| FR-05 | Store trace evidence | `TraceEvidence`, `StructuredTimestamp`, `Stakeholder` | `trace_evidence` | ACTIVE |
| FR-06 | Associate requirement and stakeholder | RequirementArtifact–Stakeholder association | `req_stakeholder_junction` | ACTIVE |
| FR-07 | Store traceability rule relationships | `TraceabilityRule` | `traceability_rule` and rule junctions | ACTIVE |
| FR-08 | Filter artifacts by type | Artifact–ArtifactType association | `artifact`, `artifact_type` | ACTIVE |
| FR-09 | Update artifact description | `Artifact.description` | `artifact` | ACTIVE |
| FR-10 | Generate traceability reports | Reporting System | artifact/link/evidence tables | REQUIRES STAKEHOLDER VALIDATION |
| FR-11 | Visualize artifacts and links | Graphic Visualization | N/A | REQUIRES STAKEHOLDER VALIDATION |
| FR-12 | Store stakeholder profile | `Stakeholder` | `stakeholder` | ACTIVE |
| FR-13 | Store six artifact subtype groups | Six subtype classes | Six subtype tables | ACTIVE |
| DIR-01 | Unique artifact IDs | `Artifact` | `artifact` primary key | ACTIVE |
| DIR-02 | Unique stakeholder IDs | `Stakeholder` | `stakeholder` primary key | ACTIVE |
| DIR-03 | Unique trace-link IDs | `TraceabilityLink` | `traceability_link` primary key | ACTIVE |
| DIR-04 | Unique artifact types | `ArtifactType` | `artifact_type` unique/not-null | ACTIVE |
| DIR-05 | Unique link kinds | `TraceLinkKind` | `trace_link_kind` unique/not-null | ACTIVE |
| DIR-06 | Valid version references | Version associations | `artifact_version` foreign keys | ACTIVE |
| DIR-07 | Valid evidence references | TraceEvidence associations | `trace_evidence` foreign keys | ACTIVE |
| DIR-08 | Valid rule junction references | `TraceabilityRule` | rule junction keys/foreign keys | ACTIVE |
| DIR-09 | Valid subtype table keys | Six subtype classes | six subtype tables | ACTIVE |
| DIR-10 | Structured timestamp fields and ranges | `StructuredTimestamp` | `structured_timestamp` | ACTIVE |
| NFR-01 | Preserve schema integrity | Database model | All declared constraints | ACTIVE |
| NFR-02 | Atomic version creation | Version associations | `artifact_version` | REQUIRES STAKEHOLDER VALIDATION |
| NFR-03 | Preserve consistency during concurrent operations | Derived from database consistency needs | Database transaction behavior | REQUIRES STAKEHOLDER VALIDATION |
| NFR-04 | Preserve version and evidence audit information | Version and TraceEvidence | `artifact_version`, `trace_evidence` | ACTIVE |

## 11. ChatGPT Review

The optimized requirements were reviewed for coverage, source traceability, internal consistency, and readiness for validation. The review found 27 unique requirement IDs: 13 functional requirements, 10 data / integrity requirements, and 4 non-functional requirements. The active requirements are sufficiently specific for continued design work; four requirements remain explicitly dependent on stakeholder decisions.

| Review Area | ChatGPT Review | Result |
|---|---|---|
| Coverage and traceability | All 27 requirement IDs appear in the requirements traceability matrix and each row includes a UML or database source basis. | PASS |
| Internal consistency | Requirement IDs are unique, the status labels are used consistently, and the statements align with the listed model and schema sources. | PASS |
| Testability | FR-01–FR-09, FR-12–FR-13, DIR-01–DIR-10, NFR-01, and NFR-04 are concrete enough to guide implementation checks. FR-10, FR-11, NFR-02, and NFR-03 still need acceptance details. | NEEDS VALIDATION |
| Open model issues | The duplicate hardware name field, the unmatched `INTERFACE_DEFINITION` value, link-type constraints, and timestamp semantics remain unresolved as documented. | NEEDS DECISION |
| Review recommendation | Proceed with the active requirements. Obtain stakeholder decisions and acceptance criteria for the validation items before baselining the complete specification. | RECOMMENDED |

## 12. Supplemental UML Operations for Detailed Modelling

The supplied instructor model defines `TraceabilityRule.isLinkValid(source: Artifact, target: Artifact): Boolean`. The operations below are supplemental design-level proposals derived from the existing FR/DIR requirements so that the detailed class diagram shows the behavior associated with its attributes and relationships. They are not presented as operations explicitly listed in the instructor source; final API details remain subject to implementation and stakeholder review.

| Class | UML Operation | Requirement mapping | Basis |
|---|---|---|---|
| Artifact | `updateDescription(newDescription: String): Boolean` | FR-09 | Update the artifact description |
| Artifact | `addVersion(version: Version): Boolean` | FR-02 | Associate a new version with its artifact |
| Version | `recordChange(changeComment: String, createdAt: StructuredTimestamp, createdBy: Stakeholder): Boolean` | FR-02 | Record version metadata and its timestamp and creator references |
| TraceabilityLink | `validate(rule: TraceabilityRule): Boolean` | FR-04 | Delegate link validation to the applicable rule |
| TraceabilityLink | `updateStatus(newStatus: TraceStatus): void` | FR-03 | Update the trace-link status |
| TraceEvidence | `capture(link: TraceabilityLink, rationale: String, notes: String, recordedAt: StructuredTimestamp, createdBy: Stakeholder): Boolean` | FR-05 | Record evidence and its required references |
| Stakeholder | `assignToRequirement(requirement: RequirementArtifact): Boolean` | FR-06 | Create the requirement–stakeholder association |
| StructuredTimestamp | `isValid(): Boolean` | DIR-10 | Check the declared field ranges |
| TraceabilityRule | `allowsLinkKind(kind: TraceLinkKind): Boolean` | FR-07 | Check whether a link kind is permitted |
| TraceabilityRule | `allowsArtifactType(type: ArtifactType): Boolean` | FR-07 | Check whether an artifact type is permitted |


[2] USE-CASE MODELLING OUTPUT
Model file type: XMI
--- Begin use-case model file content ---
<?xml version='1.0' encoding='utf-8'?>
<uml:Model xmlns:uml="http://www.eclipse.org/uml2/5.0.0/UML" xmlns:xmi="http://www.omg.org/XMI" xmi:version="2.0" xmi:id="model_use_case" name="Traceability Management System Use Cases">
  <packagedElement xmi:type="uml:Actor" xmi:id="actor_systems_engineer" name="Systems Engineer" />
  <packagedElement xmi:type="uml:Actor" xmi:id="actor_requirements_engineer" name="Requirements Engineer (proposed)" />
  <packagedElement xmi:type="uml:Actor" xmi:id="actor_developer" name="Developer (proposed)" />
  <packagedElement xmi:type="uml:Actor" xmi:id="actor_tester" name="Tester (proposed)" />
  <packagedElement xmi:type="uml:Actor" xmi:id="actor_project_manager" name="Project Manager (proposed)" />
  <packagedElement xmi:type="uml:Actor" xmi:id="actor_quality_auditor" name="Quality Auditor (proposed)" />
  <packagedElement xmi:type="uml:Component" xmi:id="component_traceability_system" name="Traceability Management System" useCase="uc_manage_artifacts uc_manage_stakeholders uc_rules uc_record_version uc_check_timestamp uc_record_evidence uc_create_link uc_validate_links uc_check_rules uc_review_history uc_visualization uc_retrieve_trace uc_reports">
    <ownedUseCase xmi:type="uml:UseCase" xmi:id="uc_manage_artifacts" name="Manage artifacts" subject="component_traceability_system" />
    <ownedUseCase xmi:type="uml:UseCase" xmi:id="uc_manage_stakeholders" name="Manage stakeholders" subject="component_traceability_system" />
    <ownedUseCase xmi:type="uml:UseCase" xmi:id="uc_rules" name="Maintain traceability rules" subject="component_traceability_system" />
    <ownedUseCase xmi:type="uml:UseCase" xmi:id="uc_record_version" name="Record artifact version" subject="component_traceability_system">
      <include xmi:type="uml:Include" xmi:id="include_1" addition="uc_check_timestamp" />
    </ownedUseCase>
    <ownedUseCase xmi:type="uml:UseCase" xmi:id="uc_check_timestamp" name="Check timestamp" subject="component_traceability_system" />
    <ownedUseCase xmi:type="uml:UseCase" xmi:id="uc_record_evidence" name="Record trace evidence" subject="component_traceability_system" />
    <ownedUseCase xmi:type="uml:UseCase" xmi:id="uc_create_link" name="Create trace link" subject="component_traceability_system">
      <include xmi:type="uml:Include" xmi:id="include_2" addition="uc_validate_links" />
    </ownedUseCase>
    <ownedUseCase xmi:type="uml:UseCase" xmi:id="uc_validate_links" name="Validate trace link" subject="component_traceability_system">
      <include xmi:type="uml:Include" xmi:id="include_3" addition="uc_check_rules" />
    </ownedUseCase>
    <ownedUseCase xmi:type="uml:UseCase" xmi:id="uc_check_rules" name="Check rule eligibility" subject="component_traceability_system" />
    <ownedUseCase xmi:type="uml:UseCase" xmi:id="uc_review_history" name="Review trace history" subject="component_traceability_system" />
    <ownedUseCase xmi:type="uml:UseCase" xmi:id="uc_visualization" name="View graphical trace" subject="component_traceability_system">
      <include xmi:type="uml:Include" xmi:id="include_4" addition="uc_retrieve_trace" />
    </ownedUseCase>
    <ownedUseCase xmi:type="uml:UseCase" xmi:id="uc_retrieve_trace" name="Retrieve trace data" subject="component_traceability_system" />
    <ownedUseCase xmi:type="uml:UseCase" xmi:id="uc_reports" name="Generate traceability report" subject="component_traceability_system">
      <include xmi:type="uml:Include" xmi:id="include_5" addition="uc_retrieve_trace" />
    </ownedUseCase>
  </packagedElement>
  <packagedElement xmi:type="uml:Association" xmi:id="assoc_actor_case_1" name="actor_systems_engineer — uc_manage_artifacts" memberEnd="_codex000000000000000000000776 _codex000000000000000000000777">
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000776" name="user" type="actor_systems_engineer" association="assoc_actor_case_1">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000778" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000779" value="1" />
    </ownedEnd>
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000777" name="requestedUseCase" type="uc_manage_artifacts" association="assoc_actor_case_1">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000780" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000781" value="1" />
    </ownedEnd>
  </packagedElement>
  <packagedElement xmi:type="uml:Association" xmi:id="assoc_actor_case_2" name="actor_systems_engineer — uc_create_link" memberEnd="_codex000000000000000000000782 _codex000000000000000000000783">
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000782" name="user" type="actor_systems_engineer" association="assoc_actor_case_2">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000784" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000785" value="1" />
    </ownedEnd>
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000783" name="requestedUseCase" type="uc_create_link" association="assoc_actor_case_2">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000786" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000787" value="1" />
    </ownedEnd>
  </packagedElement>
  <packagedElement xmi:type="uml:Association" xmi:id="assoc_actor_case_3" name="actor_systems_engineer — uc_rules" memberEnd="_codex000000000000000000000788 _codex000000000000000000000789">
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000788" name="user" type="actor_systems_engineer" association="assoc_actor_case_3">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000790" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000791" value="1" />
    </ownedEnd>
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000789" name="requestedUseCase" type="uc_rules" association="assoc_actor_case_3">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000792" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000793" value="1" />
    </ownedEnd>
  </packagedElement>
  <packagedElement xmi:type="uml:Association" xmi:id="assoc_actor_case_4" name="actor_requirements_engineer — uc_manage_artifacts" memberEnd="_codex000000000000000000000794 _codex000000000000000000000795">
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000794" name="user" type="actor_requirements_engineer" association="assoc_actor_case_4">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000796" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000797" value="1" />
    </ownedEnd>
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000795" name="requestedUseCase" type="uc_manage_artifacts" association="assoc_actor_case_4">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000798" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000799" value="1" />
    </ownedEnd>
  </packagedElement>
  <packagedElement xmi:type="uml:Association" xmi:id="assoc_actor_case_5" name="actor_requirements_engineer — uc_manage_stakeholders" memberEnd="_codex000000000000000000000800 _codex000000000000000000000801">
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000800" name="user" type="actor_requirements_engineer" association="assoc_actor_case_5">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000802" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000803" value="1" />
    </ownedEnd>
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000801" name="requestedUseCase" type="uc_manage_stakeholders" association="assoc_actor_case_5">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000804" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000805" value="1" />
    </ownedEnd>
  </packagedElement>
  <packagedElement xmi:type="uml:Association" xmi:id="assoc_actor_case_6" name="actor_requirements_engineer — uc_visualization" memberEnd="_codex000000000000000000000806 _codex000000000000000000000807">
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000806" name="user" type="actor_requirements_engineer" association="assoc_actor_case_6">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000808" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000809" value="1" />
    </ownedEnd>
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000807" name="requestedUseCase" type="uc_visualization" association="assoc_actor_case_6">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000810" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000811" value="1" />
    </ownedEnd>
  </packagedElement>
  <packagedElement xmi:type="uml:Association" xmi:id="assoc_actor_case_7" name="actor_developer — uc_record_version" memberEnd="_codex000000000000000000000812 _codex000000000000000000000813">
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000812" name="user" type="actor_developer" association="assoc_actor_case_7">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000814" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000815" value="1" />
    </ownedEnd>
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000813" name="requestedUseCase" type="uc_record_version" association="assoc_actor_case_7">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000816" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000817" value="1" />
    </ownedEnd>
  </packagedElement>
  <packagedElement xmi:type="uml:Association" xmi:id="assoc_actor_case_8" name="actor_developer — uc_create_link" memberEnd="_codex000000000000000000000818 _codex000000000000000000000819">
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000818" name="user" type="actor_developer" association="assoc_actor_case_8">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000820" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000821" value="1" />
    </ownedEnd>
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000819" name="requestedUseCase" type="uc_create_link" association="assoc_actor_case_8">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000822" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000823" value="1" />
    </ownedEnd>
  </packagedElement>
  <packagedElement xmi:type="uml:Association" xmi:id="assoc_actor_case_9" name="actor_developer — uc_record_evidence" memberEnd="_codex000000000000000000000824 _codex000000000000000000000825">
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000824" name="user" type="actor_developer" association="assoc_actor_case_9">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000826" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000827" value="1" />
    </ownedEnd>
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000825" name="requestedUseCase" type="uc_record_evidence" association="assoc_actor_case_9">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000828" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000829" value="1" />
    </ownedEnd>
  </packagedElement>
  <packagedElement xmi:type="uml:Association" xmi:id="assoc_actor_case_10" name="actor_tester — uc_validate_links" memberEnd="_codex000000000000000000000830 _codex000000000000000000000831">
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000830" name="user" type="actor_tester" association="assoc_actor_case_10">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000832" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000833" value="1" />
    </ownedEnd>
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000831" name="requestedUseCase" type="uc_validate_links" association="assoc_actor_case_10">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000834" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000835" value="1" />
    </ownedEnd>
  </packagedElement>
  <packagedElement xmi:type="uml:Association" xmi:id="assoc_actor_case_11" name="actor_tester — uc_record_evidence" memberEnd="_codex000000000000000000000836 _codex000000000000000000000837">
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000836" name="user" type="actor_tester" association="assoc_actor_case_11">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000838" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000839" value="1" />
    </ownedEnd>
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000837" name="requestedUseCase" type="uc_record_evidence" association="assoc_actor_case_11">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000840" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000841" value="1" />
    </ownedEnd>
  </packagedElement>
  <packagedElement xmi:type="uml:Association" xmi:id="assoc_actor_case_12" name="actor_tester — uc_review_history" memberEnd="_codex000000000000000000000842 _codex000000000000000000000843">
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000842" name="user" type="actor_tester" association="assoc_actor_case_12">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000844" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000845" value="1" />
    </ownedEnd>
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000843" name="requestedUseCase" type="uc_review_history" association="assoc_actor_case_12">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000846" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000847" value="1" />
    </ownedEnd>
  </packagedElement>
  <packagedElement xmi:type="uml:Association" xmi:id="assoc_actor_case_13" name="actor_project_manager — uc_reports" memberEnd="_codex000000000000000000000848 _codex000000000000000000000849">
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000848" name="user" type="actor_project_manager" association="assoc_actor_case_13">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000850" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000851" value="1" />
    </ownedEnd>
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000849" name="requestedUseCase" type="uc_reports" association="assoc_actor_case_13">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000852" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000853" value="1" />
    </ownedEnd>
  </packagedElement>
  <packagedElement xmi:type="uml:Association" xmi:id="assoc_actor_case_14" name="actor_project_manager — uc_visualization" memberEnd="_codex000000000000000000000854 _codex000000000000000000000855">
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000854" name="user" type="actor_project_manager" association="assoc_actor_case_14">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000856" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000857" value="1" />
    </ownedEnd>
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000855" name="requestedUseCase" type="uc_visualization" association="assoc_actor_case_14">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000858" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000859" value="1" />
    </ownedEnd>
  </packagedElement>
  <packagedElement xmi:type="uml:Association" xmi:id="assoc_actor_case_15" name="actor_quality_auditor — uc_review_history" memberEnd="_codex000000000000000000000860 _codex000000000000000000000861">
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000860" name="user" type="actor_quality_auditor" association="assoc_actor_case_15">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000862" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000863" value="1" />
    </ownedEnd>
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000861" name="requestedUseCase" type="uc_review_history" association="assoc_actor_case_15">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000864" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000865" value="1" />
    </ownedEnd>
  </packagedElement>
  <packagedElement xmi:type="uml:Association" xmi:id="assoc_actor_case_16" name="actor_quality_auditor — uc_reports" memberEnd="_codex000000000000000000000866 _codex000000000000000000000867">
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000866" name="user" type="actor_quality_auditor" association="assoc_actor_case_16">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000868" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000869" value="1" />
    </ownedEnd>
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000867" name="requestedUseCase" type="uc_reports" association="assoc_actor_case_16">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000870" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000871" value="1" />
    </ownedEnd>
  </packagedElement>
</uml:Model>
--- End use-case model file content ---

Actor list extracted from model:
- Systems Engineer
- Requirements Engineer (proposed)
- Developer (proposed)
- Tester (proposed)
- Project Manager (proposed)
- Quality Auditor (proposed)

Use-case inventory (stable design-stage IDs mapped to source XMI IDs):
UC-001: Manage artifacts — Execute the modelled Manage artifacts capability. (XMI uc_manage_artifacts)
UC-002: Manage stakeholders — Execute the modelled Manage stakeholders capability. (XMI uc_manage_stakeholders)
UC-003: Maintain traceability rules — Execute the modelled Maintain traceability rules capability. (XMI uc_rules)
UC-004: Record artifact version — Execute the modelled Record artifact version capability. (XMI uc_record_version)
UC-005: Check timestamp — Execute the modelled Check timestamp capability. (XMI uc_check_timestamp)
UC-006: Record trace evidence — Execute the modelled Record trace evidence capability. (XMI uc_record_evidence)
UC-007: Create trace link — Execute the modelled Create trace link capability. (XMI uc_create_link)
UC-008: Validate trace link — Execute the modelled Validate trace link capability. (XMI uc_validate_links)
UC-009: Check rule eligibility — Execute the modelled Check rule eligibility capability. (XMI uc_check_rules)
UC-010: Review trace history — Execute the modelled Review trace history capability. (XMI uc_review_history)
UC-011: View graphical trace — Execute the modelled View graphical trace capability. (XMI uc_visualization)
UC-012: Retrieve trace data — Execute the modelled Retrieve trace data capability. (XMI uc_retrieve_trace)
UC-013: Generate traceability report — Execute the modelled Generate traceability report capability. (XMI uc_reports)

[3] CLASS MODELLING OUTPUT
Model file type: XMI
--- Begin class-diagram model file content ---
<?xml version='1.0' encoding='utf-8'?>
<uml:Model xmlns:uml="http://www.eclipse.org/uml2/5.0.0/UML" xmlns:xmi="http://www.omg.org/XMI" xmi:version="2.0" xmi:id="model_class" name="Traceability Management System Classes">
  <packagedElement xmi:type="uml:Class" xmi:id="class_structuredtimestamp" name="StructuredTimestamp">
    <ownedAttribute xmi:id="class_structuredtimestamp_attr_0" name="year" type="primitive_integer" />
    <ownedAttribute xmi:id="class_structuredtimestamp_attr_1" name="month" type="primitive_integer" />
    <ownedAttribute xmi:id="class_structuredtimestamp_attr_2" name="day" type="primitive_integer" />
    <ownedAttribute xmi:id="class_structuredtimestamp_attr_3" name="hour" type="primitive_integer" />
    <ownedAttribute xmi:id="class_structuredtimestamp_attr_4" name="minute" type="primitive_integer" />
    <ownedOperation xmi:id="class_structuredtimestamp_op_0" name="isValid">
      <ownedParameter xmi:id="class_structuredtimestamp_op_0_return" name="result" direction="return" type="primitive_boolean" />
    </ownedOperation>
  </packagedElement>
  <packagedElement xmi:type="uml:Class" xmi:id="class_stakeholder" name="Stakeholder">
    <ownedAttribute xmi:id="class_stakeholder_attr_0" name="stakeholderId" type="primitive_string" />
    <ownedAttribute xmi:id="class_stakeholder_attr_1" name="name" type="primitive_string" />
    <ownedAttribute xmi:id="class_stakeholder_attr_2" name="title" type="primitive_string" />
    <ownedAttribute xmi:id="class_stakeholder_attr_3" name="role" type="primitive_string" />
    <ownedAttribute xmi:id="class_stakeholder_attr_4" name="affiliation" type="primitive_string" />
    <ownedAttribute xmi:id="class_stakeholder_attr_5" name="contactId" type="primitive_string" />
    <ownedOperation xmi:id="class_stakeholder_op_0" name="assignToRequirement">
      <ownedParameter xmi:id="class_stakeholder_op_0_in_0" name="requirement" direction="in" type="class_requirementartifact" />
      <ownedParameter xmi:id="class_stakeholder_op_0_return" name="result" direction="return" type="primitive_boolean" />
    </ownedOperation>
  </packagedElement>
  <packagedElement xmi:type="uml:Class" xmi:id="class_artifact" name="Artifact" isAbstract="true">
    <ownedAttribute xmi:id="class_artifact_attr_0" name="artifactId" type="primitive_string" />
    <ownedAttribute xmi:id="class_artifact_attr_1" name="name" type="primitive_string" />
    <ownedAttribute xmi:id="class_artifact_attr_2" name="locationURI" type="primitive_string" />
    <ownedAttribute xmi:id="class_artifact_attr_3" name="description" type="primitive_string" />
    <ownedOperation xmi:id="class_artifact_op_0" name="updateDescription">
      <ownedParameter xmi:id="class_artifact_op_0_in_0" name="newDescription" direction="in" type="primitive_string" />
      <ownedParameter xmi:id="class_artifact_op_0_return" name="result" direction="return" type="primitive_boolean" />
    </ownedOperation>
    <ownedOperation xmi:id="class_artifact_op_1" name="addVersion">
      <ownedParameter xmi:id="class_artifact_op_1_in_0" name="version" direction="in" type="class_version" />
      <ownedParameter xmi:id="class_artifact_op_1_return" name="result" direction="return" type="primitive_boolean" />
    </ownedOperation>
  </packagedElement>
  <packagedElement xmi:type="uml:Class" xmi:id="class_version" name="Version">
    <ownedAttribute xmi:id="class_version_attr_0" name="versionId" type="primitive_string" />
    <ownedAttribute xmi:id="class_version_attr_1" name="changeComment" type="primitive_string" />
    <ownedOperation xmi:id="class_version_op_0" name="recordChange">
      <ownedParameter xmi:id="class_version_op_0_in_0" name="changeComment" direction="in" type="primitive_string" />
      <ownedParameter xmi:id="class_version_op_0_in_1" name="createdAt" direction="in" type="class_structuredtimestamp" />
      <ownedParameter xmi:id="class_version_op_0_in_2" name="createdBy" direction="in" type="class_stakeholder" />
      <ownedParameter xmi:id="class_version_op_0_return" name="result" direction="return" type="primitive_boolean" />
    </ownedOperation>
  </packagedElement>
  <packagedElement xmi:type="uml:Class" xmi:id="class_traceabilitylink" name="TraceabilityLink">
    <ownedAttribute xmi:id="class_traceabilitylink_attr_0" name="linkId" type="primitive_string" />
    <ownedAttribute xmi:id="class_traceabilitylink_attr_1" name="kind" type="enum_tracelinkkind" />
    <ownedAttribute xmi:id="class_traceabilitylink_attr_2" name="status" type="enum_tracestatus" />
    <ownedOperation xmi:id="class_traceabilitylink_op_0" name="validate">
      <ownedParameter xmi:id="class_traceabilitylink_op_0_in_0" name="rule" direction="in" type="class_traceabilityrule" />
      <ownedParameter xmi:id="class_traceabilitylink_op_0_return" name="result" direction="return" type="primitive_boolean" />
    </ownedOperation>
    <ownedOperation xmi:id="class_traceabilitylink_op_1" name="updateStatus">
      <ownedParameter xmi:id="class_traceabilitylink_op_1_in_0" name="newStatus" direction="in" type="enum_tracestatus" />
    </ownedOperation>
  </packagedElement>
  <packagedElement xmi:type="uml:Class" xmi:id="class_traceevidence" name="TraceEvidence">
    <ownedAttribute xmi:id="class_traceevidence_attr_0" name="evidenceId" type="primitive_string" />
    <ownedAttribute xmi:id="class_traceevidence_attr_1" name="rationale" type="primitive_string" />
    <ownedAttribute xmi:id="class_traceevidence_attr_2" name="notes" type="primitive_string" />
    <ownedOperation xmi:id="class_traceevidence_op_0" name="capture">
      <ownedParameter xmi:id="class_traceevidence_op_0_in_0" name="link" direction="in" type="class_traceabilitylink" />
      <ownedParameter xmi:id="class_traceevidence_op_0_in_1" name="rationale" direction="in" type="primitive_string" />
      <ownedParameter xmi:id="class_traceevidence_op_0_in_2" name="notes" direction="in" type="primitive_string" />
      <ownedParameter xmi:id="class_traceevidence_op_0_in_3" name="recordedAt" direction="in" type="class_structuredtimestamp" />
      <ownedParameter xmi:id="class_traceevidence_op_0_in_4" name="createdBy" direction="in" type="class_stakeholder" />
      <ownedParameter xmi:id="class_traceevidence_op_0_return" name="result" direction="return" type="primitive_boolean" />
    </ownedOperation>
  </packagedElement>
  <packagedElement xmi:type="uml:Class" xmi:id="class_traceabilityrule" name="TraceabilityRule">
    <ownedAttribute xmi:id="class_traceabilityrule_attr_0" name="ruleId" type="primitive_string" />
    <ownedAttribute xmi:id="class_traceabilityrule_attr_1" name="permittedLinkKinds" type="enum_tracelinkkind">
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000001" value="*" />
    </ownedAttribute>
    <ownedOperation xmi:id="class_traceabilityrule_op_0" name="isLinkValid">
      <ownedParameter xmi:id="class_traceabilityrule_op_0_in_0" name="source" direction="in" type="class_artifact" />
      <ownedParameter xmi:id="class_traceabilityrule_op_0_in_1" name="target" direction="in" type="class_artifact" />
      <ownedParameter xmi:id="class_traceabilityrule_op_0_return" name="result" direction="return" type="primitive_boolean" />
    </ownedOperation>
    <ownedOperation xmi:id="class_traceabilityrule_op_1" name="allowsLinkKind">
      <ownedParameter xmi:id="class_traceabilityrule_op_1_in_0" name="kind" direction="in" type="enum_tracelinkkind" />
      <ownedParameter xmi:id="class_traceabilityrule_op_1_return" name="result" direction="return" type="primitive_boolean" />
    </ownedOperation>
    <ownedOperation xmi:id="class_traceabilityrule_op_2" name="allowsArtifactType">
      <ownedParameter xmi:id="class_traceabilityrule_op_2_in_0" name="type" direction="in" type="enum_artifacttype" />
      <ownedParameter xmi:id="class_traceabilityrule_op_2_return" name="result" direction="return" type="primitive_boolean" />
    </ownedOperation>
  </packagedElement>
  <packagedElement xmi:type="uml:Class" xmi:id="class_requirementartifact" name="RequirementArtifact">
    <ownedAttribute xmi:id="class_requirementartifact_attr_0" name="priority" type="primitive_string" />
    <generalization xmi:type="uml:Generalization" xmi:id="_codex000000000000000000000002" general="class_artifact" />
  </packagedElement>
  <packagedElement xmi:type="uml:Class" xmi:id="class_modelartifact" name="ModelArtifact">
    <ownedAttribute xmi:id="class_modelartifact_attr_0" name="modelingTool" type="primitive_string" />
    <generalization xmi:type="uml:Generalization" xmi:id="_codex000000000000000000000003" general="class_artifact" />
  </packagedElement>
  <packagedElement xmi:type="uml:Class" xmi:id="class_codeartifact" name="CodeArtifact">
    <ownedAttribute xmi:id="class_codeartifact_attr_0" name="language" type="primitive_string" />
    <generalization xmi:type="uml:Generalization" xmi:id="_codex000000000000000000000004" general="class_artifact" />
  </packagedElement>
  <packagedElement xmi:type="uml:Class" xmi:id="class_testartifact" name="TestArtifact">
    <ownedAttribute xmi:id="class_testartifact_attr_0" name="testType" type="primitive_string" />
    <generalization xmi:type="uml:Generalization" xmi:id="_codex000000000000000000000005" general="class_artifact" />
  </packagedElement>
  <packagedElement xmi:type="uml:Class" xmi:id="class_hardwareartifact" name="HardwareArtifact">
    <ownedAttribute xmi:id="class_hardwareartifact_attr_0" name="name" type="primitive_string" />
    <ownedAttribute xmi:id="class_hardwareartifact_attr_1" name="partNumber" type="primitive_string" />
    <generalization xmi:type="uml:Generalization" xmi:id="_codex000000000000000000000006" general="class_artifact" />
  </packagedElement>
  <packagedElement xmi:type="uml:Class" xmi:id="class_documentartifact" name="DocumentArtifact">
    <ownedAttribute xmi:id="class_documentartifact_attr_0" name="fileFormat" type="primitive_string" />
    <generalization xmi:type="uml:Generalization" xmi:id="_codex000000000000000000000007" general="class_artifact" />
  </packagedElement>
  <packagedElement xmi:type="uml:Enumeration" xmi:id="enum_artifacttype" name="ArtifactType">
    <ownedLiteral xmi:id="enum_artifacttype_0" name="REQUIREMENT_SPEC" />
    <ownedLiteral xmi:id="enum_artifacttype_1" name="ARCHITECTURE_MODEL" />
    <ownedLiteral xmi:id="enum_artifacttype_2" name="SOURCE_CODE" />
    <ownedLiteral xmi:id="enum_artifacttype_3" name="TEST_CASE" />
    <ownedLiteral xmi:id="enum_artifacttype_4" name="HARDWARE_SPEC" />
    <ownedLiteral xmi:id="enum_artifacttype_5" name="SIMULATION_OUTPUT" />
    <ownedLiteral xmi:id="enum_artifacttype_6" name="DOCUMENT" />
    <ownedLiteral xmi:id="enum_artifacttype_7" name="INTERFACE_DEFINITION" />
  </packagedElement>
  <packagedElement xmi:type="uml:Enumeration" xmi:id="enum_tracelinkkind" name="TraceLinkKind">
    <ownedLiteral xmi:id="enum_tracelinkkind_0" name="SATISFIES" />
    <ownedLiteral xmi:id="enum_tracelinkkind_1" name="IMPLEMENTS" />
    <ownedLiteral xmi:id="enum_tracelinkkind_2" name="VERIFIES" />
    <ownedLiteral xmi:id="enum_tracelinkkind_3" name="DERIVES_FROM" />
    <ownedLiteral xmi:id="enum_tracelinkkind_4" name="REFINES" />
    <ownedLiteral xmi:id="enum_tracelinkkind_5" name="CONFLICTS_WITH" />
    <ownedLiteral xmi:id="enum_tracelinkkind_6" name="DEPENDS_ON" />
  </packagedElement>
  <packagedElement xmi:type="uml:Enumeration" xmi:id="enum_tracestatus" name="TraceStatus">
    <ownedLiteral xmi:id="enum_tracestatus_0" name="PROPOSED" />
    <ownedLiteral xmi:id="enum_tracestatus_1" name="VALID" />
    <ownedLiteral xmi:id="enum_tracestatus_2" name="BROKEN" />
    <ownedLiteral xmi:id="enum_tracestatus_3" name="OBSOLETE" />
  </packagedElement>
  <packagedElement xmi:type="uml:PrimitiveType" xmi:id="primitive_string" name="String" />
  <packagedElement xmi:type="uml:PrimitiveType" xmi:id="primitive_integer" name="Integer" />
  <packagedElement xmi:type="uml:PrimitiveType" xmi:id="primitive_boolean" name="Boolean" />
  <packagedElement xmi:type="uml:Association" xmi:id="rel_artifact_versions" name="versions" memberEnd="_codex000000000000000000000008 _codex000000000000000000000009">
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000008" name="artifact" type="class_artifact" association="rel_artifact_versions">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000010" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000011" value="1" />
    </ownedEnd>
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000009" name="versions" type="class_version" association="rel_artifact_versions">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000012" value="0" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000013" value="-1" />
    </ownedEnd>
  </packagedElement>
  <packagedElement xmi:type="uml:Association" xmi:id="rel_version_created_at" name="created at" memberEnd="_codex000000000000000000000014 _codex000000000000000000000015">
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000014" name="versions" type="class_version" association="rel_version_created_at">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000016" value="0" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000017" value="-1" />
    </ownedEnd>
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000015" name="createdAt" type="class_structuredtimestamp" association="rel_version_created_at">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000018" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000019" value="1" />
    </ownedEnd>
  </packagedElement>
  <packagedElement xmi:type="uml:Association" xmi:id="rel_version_created_by" name="created by" memberEnd="_codex000000000000000000000020 _codex000000000000000000000021">
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000020" name="versions" type="class_version" association="rel_version_created_by">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000022" value="0" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000023" value="-1" />
    </ownedEnd>
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000021" name="createdBy" type="class_stakeholder" association="rel_version_created_by">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000024" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000025" value="1" />
    </ownedEnd>
  </packagedElement>
  <packagedElement xmi:type="uml:Association" xmi:id="rel_artifact_type" name="is of type" memberEnd="_codex000000000000000000000026 _codex000000000000000000000027">
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000026" name="artifacts" type="class_artifact" association="rel_artifact_type">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000028" value="0" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000029" value="-1" />
    </ownedEnd>
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000027" name="artifactType" type="enum_artifacttype" association="rel_artifact_type">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000030" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000031" value="1" />
    </ownedEnd>
  </packagedElement>
  <packagedElement xmi:type="uml:Association" xmi:id="rel_requirement_stakeholders" name="involves stakeholders" memberEnd="_codex000000000000000000000032 _codex000000000000000000000033">
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000032" name="requirements" type="class_requirementartifact" association="rel_requirement_stakeholders">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000034" value="0" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000035" value="-1" />
    </ownedEnd>
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000033" name="stakeholders" type="class_stakeholder" association="rel_requirement_stakeholders">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000036" value="0" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000037" value="-1" />
    </ownedEnd>
  </packagedElement>
  <packagedElement xmi:type="uml:Association" xmi:id="rel_link_source_artifact" name="source" memberEnd="_codex000000000000000000000038 _codex000000000000000000000039">
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000038" name="source" type="class_artifact" association="rel_link_source_artifact">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000040" value="0" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000041" value="-1" />
    </ownedEnd>
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000039" name="sourceLinks" type="class_traceabilitylink" association="rel_link_source_artifact">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000042" value="0" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000043" value="-1" />
    </ownedEnd>
  </packagedElement>
  <packagedElement xmi:type="uml:Association" xmi:id="rel_link_target_artifact" name="target" memberEnd="_codex000000000000000000000044 _codex000000000000000000000045">
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000044" name="target" type="class_artifact" association="rel_link_target_artifact">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000046" value="0" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000047" value="-1" />
    </ownedEnd>
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000045" name="targetLinks" type="class_traceabilitylink" association="rel_link_target_artifact">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000048" value="0" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000049" value="-1" />
    </ownedEnd>
  </packagedElement>
  <packagedElement xmi:type="uml:Association" xmi:id="rel_link_evidence" name="evidence" memberEnd="_codex000000000000000000000050 _codex000000000000000000000051">
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000050" name="links" type="class_traceabilitylink" association="rel_link_evidence">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000052" value="0" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000053" value="-1" />
    </ownedEnd>
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000051" name="evidence" type="class_traceevidence" association="rel_link_evidence">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000054" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000055" value="-1" />
    </ownedEnd>
  </packagedElement>
  <packagedElement xmi:type="uml:Association" xmi:id="rel_evidence_recorded_at" name="recorded at" memberEnd="_codex000000000000000000000056 _codex000000000000000000000057">
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000056" name="evidence" type="class_traceevidence" association="rel_evidence_recorded_at">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000058" value="0" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000059" value="-1" />
    </ownedEnd>
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000057" name="recordedAt" type="class_structuredtimestamp" association="rel_evidence_recorded_at">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000060" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000061" value="1" />
    </ownedEnd>
  </packagedElement>
  <packagedElement xmi:type="uml:Association" xmi:id="rel_evidence_created_by" name="created by" memberEnd="_codex000000000000000000000062 _codex000000000000000000000063">
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000062" name="evidence" type="class_traceevidence" association="rel_evidence_created_by">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000064" value="0" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000065" value="-1" />
    </ownedEnd>
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000063" name="createdBy" type="class_stakeholder" association="rel_evidence_created_by">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000066" value="1" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000067" value="1" />
    </ownedEnd>
  </packagedElement>
  <packagedElement xmi:type="uml:Association" xmi:id="rel_rule_artifact_types" name="allowed artifact types" memberEnd="_codex000000000000000000000068 _codex000000000000000000000069">
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000068" name="rules" type="class_traceabilityrule" association="rel_rule_artifact_types">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000070" value="0" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000071" value="-1" />
    </ownedEnd>
    <ownedEnd xmi:type="uml:Property" xmi:id="_codex000000000000000000000069" name="allowedTypes" type="enum_artifacttype" association="rel_rule_artifact_types">
      <lowerValue xmi:type="uml:LiteralInteger" xmi:id="_codex000000000000000000000072" value="0" />
      <upperValue xmi:type="uml:LiteralUnlimitedNatural" xmi:id="_codex000000000000000000000073" value="-1" />
    </ownedEnd>
  </packagedElement>
</uml:Model>
--- End class-diagram model file content ---

Class inventory (stable design-stage IDs mapped to source XMI IDs):
CL-001: StructuredTimestamp { attributes: year, month, day, hour, minute; methods: isValid } (XMI class_structuredtimestamp)
CL-002: Stakeholder { attributes: stakeholderId, name, title, role, affiliation, contactId; methods: assignToRequirement } (XMI class_stakeholder)
CL-003: Artifact { attributes: artifactId, name, locationURI, description; methods: updateDescription, addVersion } (XMI class_artifact)
CL-004: Version { attributes: versionId, changeComment; methods: recordChange } (XMI class_version)
CL-005: TraceabilityLink { attributes: linkId, kind, status; methods: validate, updateStatus } (XMI class_traceabilitylink)
CL-006: TraceEvidence { attributes: evidenceId, rationale, notes; methods: capture } (XMI class_traceevidence)
CL-007: TraceabilityRule { attributes: ruleId, permittedLinkKinds; methods: isLinkValid, allowsLinkKind, allowsArtifactType } (XMI class_traceabilityrule)
CL-008: RequirementArtifact { attributes: priority; methods: none } (XMI class_requirementartifact)
CL-009: ModelArtifact { attributes: modelingTool; methods: none } (XMI class_modelartifact)
CL-010: CodeArtifact { attributes: language; methods: none } (XMI class_codeartifact)
CL-011: TestArtifact { attributes: testType; methods: none } (XMI class_testartifact)
CL-012: HardwareArtifact { attributes: name, partNumber; methods: none } (XMI class_hardwareartifact)
CL-013: DocumentArtifact { attributes: fileFormat; methods: none } (XMI class_documentartifact)

[4] ER-DATABASE MODELLING OUTPUT
Model file type: DOT
--- Begin ER-diagram model file content ---
digraph TraceabilityERD {
  graph [rankdir=LR, splines=ortho, nodesep=0.45, ranksep=0.8];
  node [shape=record, fontname="Arial", fontsize=10];
  edge [fontname="Arial", fontsize=9];
  "artifact_type" [label="{TB-001 artifact_type|artifact_type_id: INT [PRIMARY KEY, AUTO_INCREMENT]\\ltype_name: VARCHAR(50) [NOT NULL, UNIQUE]\\l}"];
  "trace_link_kind" [label="{TB-002 trace_link_kind|link_kind_id: INT [PRIMARY KEY, AUTO_INCREMENT]\\lkind_name: VARCHAR(30) [NOT NULL, UNIQUE]\\l}"];
  "trace_status" [label="{TB-003 trace_status|trace_status_id: INT [PRIMARY KEY, AUTO_INCREMENT]\\lstatus_name: VARCHAR(20) [NOT NULL, UNIQUE]\\l}"];
  "stakeholder" [label="{TB-004 stakeholder|stakeholder_id: VARCHAR(64) [PRIMARY KEY]\\lname: VARCHAR(100) [NOT NULL]\\ltitle: VARCHAR(100) [NULLABLE]\\lrole: VARCHAR(80) [NULLABLE]\\laffiliation: VARCHAR(120) [NULLABLE]\\lcontact_id: VARCHAR(100) [UNIQUE, NULLABLE]\\l}"];
  "structured_timestamp" [label="{TB-005 structured_timestamp|ts_id: INT [PRIMARY KEY, AUTO_INCREMENT]\\lYear: INT [NOT NULL]\\lMonth: INT [NOT NULL]\\lDay: INT [NOT NULL]\\lHour: INT [NOT NULL]\\lMinute: INT [NOT NULL]\\l}"];
  "artifact" [label="{TB-006 artifact|artifact_id: VARCHAR(64) [PRIMARY KEY]\\lName: VARCHAR(120) [NOT NULL]\\llocation_uri: VARCHAR(255) [NOT NULL]\\ldescription: TEXT [NULLABLE]\\lartifact_type_id: INT [FOREIGN KEY REFERENCES artifact_type(artifact_type_id), NOT NULL]\\l}"];
  "artifact_requirement" [label="{TB-007 artifact_requirement|artifact_id: VARCHAR(64) [PRIMARY KEY, FOREIGN KEY REFERENCES artifact(artifact_id)]\\lpriority: VARCHAR(20) [NULLABLE]\\l}"];
  "artifact_model" [label="{TB-008 artifact_model|artifact_id: VARCHAR(64) [PRIMARY KEY, FOREIGN KEY REFERENCES artifact(artifact_id)]\\lmodeling_tool: VARCHAR(80) [NULLABLE]\\l}"];
  "artifact_code" [label="{TB-009 artifact_code|artifact_id: VARCHAR(64) [PRIMARY KEY, FOREIGN KEY REFERENCES artifact(artifact_id)]\\llanguage: VARCHAR(50) [NULLABLE]\\l}"];
  "artifact_test" [label="{TB-010 artifact_test|artifact_id: VARCHAR(64) [PRIMARY KEY, FOREIGN KEY REFERENCES artifact(artifact_id)]\\ltest_type: VARCHAR(50) [NULLABLE]\\l}"];
  "artifact_hardware" [label="{TB-011 artifact_hardware|artifact_id: VARCHAR(64) [PRIMARY KEY, FOREIGN KEY REFERENCES artifact(artifact_id)]\\lname: VARCHAR(120) [NOT NULL]\\lpart_number: VARCHAR(80) [NULLABLE]\\l}"];
  "artifact_document" [label="{TB-012 artifact_document|artifact_id: VARCHAR(64) [PRIMARY KEY, FOREIGN KEY REFERENCES artifact(artifact_id)]\\lfile_format: VARCHAR(30) [NULLABLE]\\l}"];
  "artifact_version" [label="{TB-013 artifact_version|version_id: VARCHAR(64) [PRIMARY KEY]\\lartifact_id: VARCHAR(64) [FOREIGN KEY REFERENCES artifact(artifact_id), NOT NULL]\\lchange_comment: TEXT [NULLABLE]\\lts_created_at: INT [FOREIGN KEY REFERENCES structured_timestamp(ts_id), NOT NULL]\\lcreated_by_stakeholder_id: VARCHAR(64) [FOREIGN KEY REFERENCES stakeholder(stakeholder_id), NOT NULL]\\l}"];
  "traceability_link" [label="{TB-014 traceability_link|link_id: VARCHAR(64) [PRIMARY KEY]\\lsource_artifact_id: VARCHAR(64) [FOREIGN KEY REFERENCES artifact(artifact_id), NOT NULL]\\ltarget_artifact_id: VARCHAR(64) [FOREIGN KEY REFERENCES artifact(artifact_id), NOT NULL]\\llink_kind_id: INT [FOREIGN KEY REFERENCES trace_link_kind(link_kind_id), NOT NULL]\\ltrace_status_id: INT [FOREIGN KEY REFERENCES trace_status(trace_status_id), NOT NULL]\\l}"];
  "trace_evidence" [label="{TB-015 trace_evidence|evidence_id: VARCHAR(64) [PRIMARY KEY]\\ltrace_link_id: VARCHAR(64) [FOREIGN KEY REFERENCES traceability_link(link_id), NOT NULL]\\lrationale: TEXT [NULLABLE]\\lnotes: TEXT [NULLABLE]\\lts_recorded_at: INT [FOREIGN KEY REFERENCES structured_timestamp(ts_id), NOT NULL]\\lcreated_by_stakeholder_id: VARCHAR(64) [FOREIGN KEY REFERENCES stakeholder(stakeholder_id), NOT NULL]\\l}"];
  "traceability_rule" [label="{TB-016 traceability_rule|rule_id: VARCHAR(64) [PRIMARY KEY]\\lrule_description: TEXT [NULLABLE]\\l}"];
  "rule_allowed_link_kind_junction" [label="{TB-017 rule_allowed_link_kind_junction|rule_id: VARCHAR(64) [FOREIGN KEY REFERENCES traceability_rule(rule_id), COMPOSITE PRIMARY KEY]\\llink_kind_id: INT [FOREIGN KEY REFERENCES trace_link_kind(link_kind_id), COMPOSITE PRIMARY KEY]\\l}"];
  "trace_rule_artifacttype_junction" [label="{TB-018 trace_rule_artifacttype_junction|rule_id: VARCHAR(64) [FOREIGN KEY REFERENCES traceability_rule(rule_id), COMPOSITE PRIMARY KEY]\\lartifact_type_id: INT [FOREIGN KEY REFERENCES artifact_type(artifact_type_id), COMPOSITE PRIMARY KEY]\\l}"];
  "req_stakeholder_junction" [label="{TB-019 req_stakeholder_junction|req_artifact_id: VARCHAR(64) [FOREIGN KEY REFERENCES artifact_requirement(artifact_id), COMPOSITE PRIMARY KEY]\\lstakeholder_id: VARCHAR(64) [FOREIGN KEY REFERENCES stakeholder(stakeholder_id), COMPOSITE PRIMARY KEY]\\l}"];
  "artifact" -> "artifact_type" [label="artifact_type_id", arrowhead=vee];
  "artifact_code" -> "artifact" [label="artifact_id", arrowhead=vee];
  "artifact_document" -> "artifact" [label="artifact_id", arrowhead=vee];
  "artifact_hardware" -> "artifact" [label="artifact_id", arrowhead=vee];
  "artifact_model" -> "artifact" [label="artifact_id", arrowhead=vee];
  "artifact_requirement" -> "artifact" [label="artifact_id", arrowhead=vee];
  "artifact_test" -> "artifact" [label="artifact_id", arrowhead=vee];
  "artifact_version" -> "artifact" [label="artifact_id", arrowhead=vee];
  "artifact_version" -> "stakeholder" [label="created_by_stakeholder_id", arrowhead=vee];
  "artifact_version" -> "structured_timestamp" [label="ts_created_at", arrowhead=vee];
  "req_stakeholder_junction" -> "artifact_requirement" [label="req_artifact_id", arrowhead=vee];
  "req_stakeholder_junction" -> "stakeholder" [label="stakeholder_id", arrowhead=vee];
  "rule_allowed_link_kind_junction" -> "trace_link_kind" [label="link_kind_id", arrowhead=vee];
  "rule_allowed_link_kind_junction" -> "traceability_rule" [label="rule_id", arrowhead=vee];
  "trace_evidence" -> "stakeholder" [label="created_by_stakeholder_id", arrowhead=vee];
  "trace_evidence" -> "structured_timestamp" [label="ts_recorded_at", arrowhead=vee];
  "trace_evidence" -> "traceability_link" [label="trace_link_id", arrowhead=vee];
  "trace_rule_artifacttype_junction" -> "artifact_type" [label="artifact_type_id", arrowhead=vee];
  "trace_rule_artifacttype_junction" -> "traceability_rule" [label="rule_id", arrowhead=vee];
  "traceability_link" -> "artifact" [label="source_artifact_id", arrowhead=vee];
  "traceability_link" -> "artifact" [label="target_artifact_id", arrowhead=vee];
  "traceability_link" -> "trace_link_kind" [label="link_kind_id", arrowhead=vee];
  "traceability_link" -> "trace_status" [label="trace_status_id", arrowhead=vee];
}
--- End ER-diagram model file content ---

Table inventory:
TB-001: artifact_type { artifact_type_id: INT [PRIMARY KEY, AUTO_INCREMENT]; type_name: VARCHAR(50) [NOT NULL, UNIQUE] }
TB-002: trace_link_kind { link_kind_id: INT [PRIMARY KEY, AUTO_INCREMENT]; kind_name: VARCHAR(30) [NOT NULL, UNIQUE] }
TB-003: trace_status { trace_status_id: INT [PRIMARY KEY, AUTO_INCREMENT]; status_name: VARCHAR(20) [NOT NULL, UNIQUE] }
TB-004: stakeholder { stakeholder_id: VARCHAR(64) [PRIMARY KEY]; name: VARCHAR(100) [NOT NULL]; title: VARCHAR(100) [NULLABLE]; role: VARCHAR(80) [NULLABLE]; affiliation: VARCHAR(120) [NULLABLE]; contact_id: VARCHAR(100) [UNIQUE, NULLABLE] }
TB-005: structured_timestamp { ts_id: INT [PRIMARY KEY, AUTO_INCREMENT]; Year: INT [NOT NULL]; Month: INT [NOT NULL]; Day: INT [NOT NULL]; Hour: INT [NOT NULL]; Minute: INT [NOT NULL] }
TB-006: artifact { artifact_id: VARCHAR(64) [PRIMARY KEY]; Name: VARCHAR(120) [NOT NULL]; location_uri: VARCHAR(255) [NOT NULL]; description: TEXT [NULLABLE]; artifact_type_id: INT [FOREIGN KEY REFERENCES artifact_type(artifact_type_id), NOT NULL] }
TB-007: artifact_requirement { artifact_id: VARCHAR(64) [PRIMARY KEY, FOREIGN KEY REFERENCES artifact(artifact_id)]; priority: VARCHAR(20) [NULLABLE] }
TB-008: artifact_model { artifact_id: VARCHAR(64) [PRIMARY KEY, FOREIGN KEY REFERENCES artifact(artifact_id)]; modeling_tool: VARCHAR(80) [NULLABLE] }
TB-009: artifact_code { artifact_id: VARCHAR(64) [PRIMARY KEY, FOREIGN KEY REFERENCES artifact(artifact_id)]; language: VARCHAR(50) [NULLABLE] }
TB-010: artifact_test { artifact_id: VARCHAR(64) [PRIMARY KEY, FOREIGN KEY REFERENCES artifact(artifact_id)]; test_type: VARCHAR(50) [NULLABLE] }
TB-011: artifact_hardware { artifact_id: VARCHAR(64) [PRIMARY KEY, FOREIGN KEY REFERENCES artifact(artifact_id)]; name: VARCHAR(120) [NOT NULL]; part_number: VARCHAR(80) [NULLABLE] }
TB-012: artifact_document { artifact_id: VARCHAR(64) [PRIMARY KEY, FOREIGN KEY REFERENCES artifact(artifact_id)]; file_format: VARCHAR(30) [NULLABLE] }
TB-013: artifact_version { version_id: VARCHAR(64) [PRIMARY KEY]; artifact_id: VARCHAR(64) [FOREIGN KEY REFERENCES artifact(artifact_id), NOT NULL]; change_comment: TEXT [NULLABLE]; ts_created_at: INT [FOREIGN KEY REFERENCES structured_timestamp(ts_id), NOT NULL]; created_by_stakeholder_id: VARCHAR(64) [FOREIGN KEY REFERENCES stakeholder(stakeholder_id), NOT NULL] }
TB-014: traceability_link { link_id: VARCHAR(64) [PRIMARY KEY]; source_artifact_id: VARCHAR(64) [FOREIGN KEY REFERENCES artifact(artifact_id), NOT NULL]; target_artifact_id: VARCHAR(64) [FOREIGN KEY REFERENCES artifact(artifact_id), NOT NULL]; link_kind_id: INT [FOREIGN KEY REFERENCES trace_link_kind(link_kind_id), NOT NULL]; trace_status_id: INT [FOREIGN KEY REFERENCES trace_status(trace_status_id), NOT NULL] }
TB-015: trace_evidence { evidence_id: VARCHAR(64) [PRIMARY KEY]; trace_link_id: VARCHAR(64) [FOREIGN KEY REFERENCES traceability_link(link_id), NOT NULL]; rationale: TEXT [NULLABLE]; notes: TEXT [NULLABLE]; ts_recorded_at: INT [FOREIGN KEY REFERENCES structured_timestamp(ts_id), NOT NULL]; created_by_stakeholder_id: VARCHAR(64) [FOREIGN KEY REFERENCES stakeholder(stakeholder_id), NOT NULL] }
TB-016: traceability_rule { rule_id: VARCHAR(64) [PRIMARY KEY]; rule_description: TEXT [NULLABLE] }
TB-017: rule_allowed_link_kind_junction { rule_id: VARCHAR(64) [FOREIGN KEY REFERENCES traceability_rule(rule_id), COMPOSITE PRIMARY KEY]; link_kind_id: INT [FOREIGN KEY REFERENCES trace_link_kind(link_kind_id), COMPOSITE PRIMARY KEY] }
TB-018: trace_rule_artifacttype_junction { rule_id: VARCHAR(64) [FOREIGN KEY REFERENCES traceability_rule(rule_id), COMPOSITE PRIMARY KEY]; artifact_type_id: INT [FOREIGN KEY REFERENCES artifact_type(artifact_type_id), COMPOSITE PRIMARY KEY] }
TB-019: req_stakeholder_junction { req_artifact_id: VARCHAR(64) [FOREIGN KEY REFERENCES artifact_requirement(artifact_id), COMPOSITE PRIMARY KEY]; stakeholder_id: VARCHAR(64) [FOREIGN KEY REFERENCES stakeholder(stakeholder_id), COMPOSITE PRIMARY KEY] }

===== INPUT ARTIFACTS END =====

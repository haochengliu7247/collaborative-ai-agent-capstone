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

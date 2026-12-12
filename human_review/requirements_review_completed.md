# Requirements Review and Revision

## Review scope

This document completes Assignment 2 using the unchanged AI-generated requirements in `outputs/01_requirements_raw.md` and the instructor model in `inputs/instructor_source.md`. The original run produced 10 functional requirements, 8 data/integrity requirements, and 4 non-functional requirements. The raw AI output is preserved separately and is not overwritten by this review.

The review applies the instructor's three tests: clarity, specificity, and completeness. `Modify` means the original capability is retained but the wording is made testable. `Add` means a separate capability in the source model is not represented by an existing formal requirement. `Accept` means the statement is sufficiently clear and complete for this source.

## Decision summary

- Modify: 18 original requirements
- Accept: 4 original requirements
- Add: 3 new functional requirements
- Final revised set: 25 requirements

## Completed review table

| No. | Requirement (as generated) | AI Agent Comment | Student Comment | Decision |
| --- | --- | --- | --- | --- |
| FR-01 | The system shall store artifact metadata including ID, name, URI, description, and artifact type. | Clarity: 'store' does not say whether the system creates or updates a record. Specificity: it uses display labels instead of exact fields such as artifact_id, location_uri, and artifact_type_id. Completeness: the required foreign-key relationship and unique ID are omitted. | I agree that this needs modification. The main fields are listed, but the database fields, creation behavior, and artifact-type reference are not explicit. | Modify |
| FR-02 | The system shall record artifact versions with change comments, timestamps, and creator stakeholder IDs. | Clarity: 'record' is not an exact operation. Specificity: version_id, the parent artifact_id, and the timestamp key are missing. Completeness: the required artifact, timestamp, and stakeholder references are not stated. | I agree. The version ID and the artifact to which the version belongs must be explicit before this can be implemented and tested. | Modify |
| FR-03 | The system shall store trace links with source/target artifact IDs, link kind, and status. | Clarity: 'store trace links' hides the create and persist behavior. Specificity: link_id and the exact foreign-key fields are missing. Completeness: the source, target, enumerated kind, and status must be validated. | I agree. The statement contains the core data but omits the unique link ID and the reference constraints needed for a complete requirement. | Modify |
| FR-04 | The system shall validate trace links using `TraceabilityRule.isLinkValid()` based on permitted link kinds and artifact types. | Clarity: the validation point and inputs are not stated. Specificity: proposed source and target artifacts and the rule associations are not named. Completeness: the source does not define all `isLinkValid()` decision semantics. | I agree. The input artifacts, Boolean result, and permitted link-kind and artifact-type relationships should be explicit; the detailed algorithm still needs stakeholder confirmation. | Modify |
| FR-05 | The system shall record trace evidence with rationale, notes, timestamps, and creator stakeholder IDs. | Clarity: 'record evidence' is broad. Specificity: evidence_id, trace_link_id, and the timestamp key are omitted. Completeness: the parent trace link and all required references are not identified. | I agree. The requirement must state which trace link owns the evidence and how the timestamp and creator are linked. | Modify |
| FR-06 | The system shall associate stakeholders with requirement artifacts. | Clarity: 'associate' does not say how the relationship is persisted. Specificity: req_artifact_id and stakeholder_id are missing. Completeness: the many-to-many junction and duplicate-prevention rule are not named. | I agree. The junction table and its two key fields must be specified so that different implementations produce the same result. | Modify |
| FR-07 | The system shall enforce traceability rules by defining permitted link kinds and artifact types. | Clarity: 'enforce' and 'defining' describe different actions. Specificity: rule_id and the junction columns are missing. Completeness: the point at which the rule is applied to link validation is unclear. | I agree. This requirement should describe how rules are stored, while FR-04 should describe how a proposed link is validated. | Modify |
| FR-08 | The system shall retrieve artifacts filtered by artifact type. | Clarity: the retrieval goal is clear. Specificity: the target collection and artifact-type filter are named. Completeness: query or interface syntax is unspecified, but that is an implementation detail for this model. | I consider this acceptable. The target objects and filter condition are clear enough, and the exact query or interface is outside the supplied model. | Accept |
| FR-09 | The system shall allow updating artifact descriptions. | Clarity: the field to update is named. Specificity: the artifact key, new value, and result are missing. Completeness: behavior for an unknown artifact is not defined. | I agree that it needs modification. It should identify the artifact by artifact_id and state that the description field is updated. | Modify |
| FR-10 | The system shall generate traceability reports using trace link, artifact, and evidence data. | Clarity: 'generate reports' is broad. Specificity: report types, minimum contents, and output are missing. Completeness: the source says that different reports exist but gives no concrete report behavior. | I agree. A minimum report content should be stated, while the exact format and report variants can remain a later stakeholder decision. | Modify |
| DIR-01 | Each artifact shall have a unique `artifact_id`. | Clarity: the unique artifact_id condition is unambiguous. Specificity: the exact key is named. Completeness: the source schema supplies the data type and primary-key detail. | I consider this acceptable because the field and uniqueness condition are explicit and directly supported by the source table. | Accept |
| DIR-02 | Each stakeholder shall have a unique `stakeholder_id`. | Clarity: the unique stakeholder_id condition is unambiguous. Specificity: the exact key is named. Completeness: the source schema supplies the primary-key detail. | I consider this acceptable because the field and uniqueness condition are explicit and directly supported by the source table. | Accept |
| DIR-03 | Each trace link shall have a unique `link_id`. | Clarity: the unique link_id condition is unambiguous. Specificity: the exact key is named. Completeness: the source schema supplies the primary-key detail. | I consider this acceptable because the field and uniqueness condition are explicit and directly supported by the source table. | Accept |
| DIR-04 | Artifact types shall be unique and non-null. | Clarity: 'artifact types' could mean rows or the type_name field. Specificity: the exact column and source-defined values are not stated. Completeness: the artifact_type_id relationship is not mentioned. | I agree that it needs modification. The statement should name artifact_type.type_name and state the required catalog values and constraints. | Modify |
| DIR-05 | Trace link kinds shall be unique and non-null. | Clarity: 'trace link kinds' could mean rows or kind_name. Specificity: the exact column and source-defined enumeration are not stated. Completeness: the link_kind_id relationship is omitted. | I agree. The requirement should identify trace_link_kind.kind_name and the allowed TraceLinkKind values. | Modify |
| DIR-06 | Artifact versions must reference valid artifacts and stakeholders. | Clarity: 'valid' is vague. Specificity: artifact_id and created_by_stakeholder_id are not named in the requirement. Completeness: the required ts_created_at reference is also missing. | I agree. The three foreign-key columns and their referenced tables should be stated explicitly. | Modify |
| DIR-07 | Trace evidence must reference valid trace links and stakeholders. | Clarity: 'valid' is vague. Specificity: trace_link_id and created_by_stakeholder_id are not named. Completeness: the recorded timestamp reference and evidence parent relationship are missing. | I agree. The requirement should name trace_link_id, ts_recorded_at, and created_by_stakeholder_id. | Modify |
| DIR-08 | Traceability rules must reference valid artifact types and link kinds. | Clarity: the referenced objects are understandable, but 'valid' is not defined. Specificity: rule_id and both junction tables are missing. Completeness: the composite relationship constraints are not stated. | I agree. The two rule junctions and their composite keys should be included so the allowed combinations are enforceable. | Modify |
| NFR-01 | The system shall maintain referential integrity for all database relationships. | Clarity: the intent is clear, but 'all database relationships' is too broad to test. Specificity: primary-key, unique, not-null, and foreign-key constraints are not named. Completeness: no acceptance condition is provided. | I agree. The requirement should identify the constraint classes and the 19-table traceability schema as the scope. | Modify |
| NFR-02 | The system shall ensure atomicity for artifact version creation operations. | Clarity: the transaction boundary and rollback behavior are undefined. Specificity: no condition identifies what must be committed together. Completeness: the supplied schema does not itself establish this non-functional requirement. | I agree that it needs modification and stakeholder validation. If atomic version creation is required, the transaction and rollback condition must be written; otherwise it should not be treated as a final commitment. | Modify |
| NFR-03 | The system shall support concurrent stakeholder interactions without data corruption. | Clarity: 'concurrent' and 'data corruption' are undefined. Specificity: user count, operations, isolation target, and test condition are missing. Completeness: concurrency is not stated in the supplied UML or database source. | I agree that it needs modification and stakeholder validation. A measurable consistency test and a concurrency target are required before implementation. | Modify |
| NFR-04 | The system shall preserve audit trails for all artifact and trace link modifications. | Clarity: 'all modifications' is broad. Specificity: the fields and records used for auditing are not named. Completeness: the model records artifact versions and trace evidence, but no explicit trace-link change-history table. | I agree. The final requirement should be limited to the audit records represented by artifact_version and trace_evidence, or a new audit structure must be added. | Modify |
| FR-11 (new) | No formal requirement is present. The source framework and AI scope mention graphical visualization of traceability information. | The capability appears in the source framework and the AI system boundary, but the AI output gives it no formal requirement ID or behavior. | This is a separate output capability, so I will add a testable requirement for displaying artifact and trace-link relationships. | Add |
| FR-12 (new) | No formal requirement is present. The source contains a Stakeholder class and stakeholder table, while the AI output only assigns stakeholders to requirements. | The AI output does not require creating or retrieving stakeholder profile records, even though the source defines their fields. | This is a separate stakeholder-record capability, so I will add it and name all source fields. | Add |
| FR-13 (new) | No formal requirement is present. The source defines subtype classes and tables for requirements, models, code, tests, hardware, and documents. | FR-01 covers only base Artifact fields and does not require persistence of subtype-specific attributes. | This is a separate data capability revealed by the source model, so I will add it with the six subtype field groups. | Add |

## Revised and added requirements

The following set is the post-review version. The four accepted requirements retain their meaning; the remaining original requirements are rewritten below, and FR-11 through FR-13 are new rows.

| ID | Revised requirement | Status | Source basis |
| --- | --- | --- | --- |
| FR-01 | The system shall create an artifact record containing artifact_id, name, location_uri, description, and artifact_type_id, with artifact_id unique and artifact_type_id referencing artifact_type. | Modified | UML Artifact and database artifact |
| FR-02 | The system shall create an artifact_version record containing version_id, artifact_id, change_comment, ts_created_at, and created_by_stakeholder_id, with references to an existing artifact, timestamp, and stakeholder. | Modified | UML Version and database artifact_version |
| FR-03 | The system shall create a traceability_link record containing link_id, source_artifact_id, target_artifact_id, link_kind_id, and trace_status_id, with all referenced records existing before the link is committed. | Modified | UML TraceabilityLink and database traceability_link |
| FR-04 | The system shall evaluate a proposed source and target artifact pair by calling TraceabilityRule.isLinkValid and shall return a Boolean result based on the rule's permitted link kinds and allowed artifact types. | Modified | UML TraceabilityRule and its ArtifactType associations |
| FR-05 | The system shall create a trace_evidence record containing evidence_id, trace_link_id, rationale, notes, ts_recorded_at, and created_by_stakeholder_id, with references to an existing trace link, timestamp, and stakeholder. | Modified | UML TraceEvidence and database trace_evidence |
| FR-06 | The system shall persist each RequirementArtifact-Stakeholder association as a req_stakeholder_junction row containing req_artifact_id and stakeholder_id, with the pair forming the composite key. | Modified | UML RequirementArtifact-Stakeholder association and database req_stakeholder_junction |
| FR-07 | The system shall store each traceability rule in traceability_rule and shall store its permitted link kinds and artifact types in rule_allowed_link_kind_junction and trace_rule_artifacttype_junction rows keyed by rule_id. | Modified | UML TraceabilityRule and the two rule junction tables |
| FR-08 | The system shall retrieve artifacts filtered by artifact type. | Accepted | UML Artifact-ArtifactType association and database artifact |
| FR-09 | The system shall update the description field of the artifact record identified by artifact_id and shall return the updated record. | Modified | UML Artifact.description and database artifact |
| FR-10 | The system shall generate a traceability report containing artifact identifiers and names, source and target artifact identifiers, link kind, link status, and associated evidence rationale and notes. | Modified | Source Reporting System statement plus traceability_link, artifact, and trace_evidence |
| FR-11 | The system shall display a graphical view of artifacts and traceability links, including source and target relationships and the link kind and status. | Added | Source Graphic Visualization statement and component interaction graphic |
| FR-12 | The system shall create and retrieve stakeholder records containing stakeholder_id, name, title, role, affiliation, and contact_id, with stakeholder_id unique. | Added | UML Stakeholder and database stakeholder |
| FR-13 | The system shall store subtype-specific artifact data in the corresponding tables: RequirementArtifact.priority, ModelArtifact.modelingTool, CodeArtifact.language, TestArtifact.testType, HardwareArtifact.name and partNumber, and DocumentArtifact.fileFormat. | Added | UML subclasses and artifact subtype tables |
| DIR-01 | Each artifact shall have a unique artifact_id primary key. | Accepted | Database artifact |
| DIR-02 | Each stakeholder shall have a unique stakeholder_id primary key. | Accepted | Database stakeholder |
| DIR-03 | Each trace link shall have a unique link_id primary key. | Accepted | Database traceability_link |
| DIR-04 | The system shall enforce artifact_type.type_name as NOT NULL and UNIQUE, with the initial catalog containing the eight ArtifactType values defined by the source model. | Modified | UML ArtifactType and database artifact_type |
| DIR-05 | The system shall enforce trace_link_kind.kind_name as NOT NULL and UNIQUE, with the catalog containing the seven TraceLinkKind values defined by the source model. | Modified | UML TraceLinkKind and database trace_link_kind |
| DIR-06 | Each artifact_version row shall reference an existing artifact through artifact_id, an existing structured_timestamp through ts_created_at, and an existing stakeholder through created_by_stakeholder_id. | Modified | Database artifact_version |
| DIR-07 | Each trace_evidence row shall reference an existing traceability link through trace_link_id, an existing structured_timestamp through ts_recorded_at, and an existing stakeholder through created_by_stakeholder_id. | Modified | Database trace_evidence |
| DIR-08 | Each traceability rule shall reference allowed link kinds through rule_allowed_link_kind_junction and allowed artifact types through trace_rule_artifacttype_junction; each junction shall enforce its declared composite primary key and foreign keys. | Modified | Database rule junction tables |
| NFR-01 | The system shall enforce the declared primary-key, UNIQUE, NOT NULL, and foreign-key constraints across the 19 traceability tables. | Modified | Relational schema constraints |
| NFR-02 | The system shall create an artifact version and its required timestamp and creator references atomically; if any required reference fails validation, no partial version record shall be committed. | Modified; stakeholder validation required | Derived transaction requirement; not explicit in source schema |
| NFR-03 | The system shall preserve primary-key, foreign-key, UNIQUE, and NOT NULL constraints when concurrent stakeholders create or update traceability records; acceptance testing shall verify that concurrent operations produce no constraint violations or lost committed records. | Modified; concurrency target requires stakeholder validation | Derived concurrency requirement; not explicit in source schema |
| NFR-04 | The system shall preserve the audit records represented by artifact_version and trace_evidence, including identifiers, timestamps, responsible stakeholder IDs, version change comments, evidence rationale, and notes. | Modified | Database artifact_version and trace_evidence |

## Scope and validation notes

1. The source interaction graphic also mentions UML/system-artifact import, RDF trace-link ontology import, and website input/output. The AI-generated system boundary explicitly excludes external tool integrations beyond artifact URIs, and the source does not define the import or website behavior in enough detail. Those items are therefore recorded as scope questions rather than silently accepted as final requirements.
2. NFR-02 and NFR-03 are retained only as modified, derived requirements. Their transaction and concurrency targets must be confirmed by the stakeholder before implementation and final acceptance testing.
3. FR-04 still requires stakeholder clarification of the detailed `isLinkValid` algorithm. The revised requirement fixes the inputs and result without inventing unsupported rule semantics.
4. The AI confidence labels are evidence about the generating model's confidence, not acceptance decisions. The decisions above are based on the instructor's review criteria.

## Submission checklist

- Keep `outputs/01_requirements_raw.md` unchanged.
- Submit this review table with one row for every original requirement and each explicitly added requirement.
- Submit the revised requirement set and update the traceability matrix to use FR-01 through FR-13, DIR-01 through DIR-08, and NFR-01 through NFR-04.
- Confirm NFR-02 and NFR-03 with the stakeholder before treating them as committed requirements.
## Updated Requirements Traceability Matrix

| ID | Requirement summary | UML source | Database source |
| --- | --- | --- | --- |
| FR-01 | Create base artifact record | UML Artifact | artifact |
| FR-02 | Create artifact version with creator and timestamp | UML Version, StructuredTimestamp, Stakeholder | artifact_version, structured_timestamp, stakeholder |
| FR-03 | Create source-to-target traceability link | UML TraceabilityLink | traceability_link, artifact, trace_link_kind, trace_status |
| FR-04 | Validate a proposed link against traceability rules | UML TraceabilityRule.isLinkValid, ArtifactType associations | traceability_rule and rule junction tables |
| FR-05 | Create evidence attached to a trace link | UML TraceEvidence, StructuredTimestamp, Stakeholder | trace_evidence, traceability_link, structured_timestamp, stakeholder |
| FR-06 | Persist RequirementArtifact-Stakeholder association | UML RequirementArtifact-Stakeholder association | req_stakeholder_junction, artifact_requirement, stakeholder |
| FR-07 | Store allowed traceability rule relationships | UML TraceabilityRule | traceability_rule, rule_allowed_link_kind_junction, trace_rule_artifacttype_junction |
| FR-08 | Retrieve artifacts by type | UML Artifact-ArtifactType association | artifact, artifact_type |
| FR-09 | Update an artifact description | UML Artifact.description | artifact |
| FR-10 | Generate report from links, artifacts, and evidence | Source Reporting System statement | artifact, traceability_link, trace_evidence |
| FR-11 | Display graphical artifact and link relationships | Source Graphic Visualization statement | artifact and traceability_link data; no dedicated visualization table |
| FR-12 | Create and retrieve stakeholder records | UML Stakeholder | stakeholder |
| FR-13 | Store subtype-specific artifact attributes | UML artifact subclasses | artifact_requirement, artifact_model, artifact_code, artifact_test, artifact_hardware, artifact_document |
| DIR-01 | Unique artifact identifier | UML Artifact.artifactId | artifact.artifact_id primary key |
| DIR-02 | Unique stakeholder identifier | UML Stakeholder.stakeholderId | stakeholder.stakeholder_id primary key |
| DIR-03 | Unique trace-link identifier | UML TraceabilityLink.linkId | traceability_link.link_id primary key |
| DIR-04 | Unique and non-null artifact type names | UML ArtifactType | artifact_type.type_name UNIQUE NOT NULL |
| DIR-05 | Unique and non-null trace-link kind names | UML TraceLinkKind | trace_link_kind.kind_name UNIQUE NOT NULL |
| DIR-06 | Foreign keys for artifact versions | UML Version associations | artifact_version FKs to artifact, structured_timestamp, stakeholder |
| DIR-07 | Foreign keys for trace evidence | UML TraceEvidence associations | trace_evidence FKs to traceability_link, structured_timestamp, stakeholder |
| DIR-08 | Foreign keys and composite keys for trace rules | UML TraceabilityRule associations | rule_allowed_link_kind_junction and trace_rule_artifacttype_junction |
| NFR-01 | Enforce relational constraints across the schema | UML associations and database design | all 19 traceability tables |
| NFR-02 | Atomic artifact-version creation | Derived from Version and timestamp/creator associations | artifact_version, structured_timestamp, stakeholder |
| NFR-03 | Constraint-preserving concurrent updates | Derived database consistency requirement | primary, unique, not-null, and foreign-key constraints |
| NFR-04 | Preserve modeled version and evidence audit records | UML Version and TraceEvidence | artifact_version and trace_evidence |

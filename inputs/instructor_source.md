# Instructor Source: Traceability New Model

Original source heading: **Artifact Traceability System: UML Class Diagram & Relational Database Design**

Source file: `Traceability new model.docx`  
Source SHA-256: `61d5744b0b6e422a55c156ee72e79c2e67b9154093a54e3234aac906a6285e86`

This is a compact transcription of the substantive framework description, component-interaction graphic, UML content, and relational schema in the instructor-supplied document. Original terminology, multiplicities, attributes, types, and constraints are retained. Repeated renderings of the same UML content were consolidated; page/UI noise, generation-failure messages, and instructions about copying or rendering diagrams were omitted. No model inconsistency has been repaired.

## 1. Traceability Framework for Safety Critical Systems

- **Traceability UML Model:** a Class diagram that represents a collection of classes mainly, the trace links, artifacts, and user Information.
- **Traceability Database:** Stores the information obtained from the Traceability Model.
- **Trace Links Taxonomy:** categorizes the trace links obtained from various domains.
- **Traceability Management System (TMS):** based on the UML model and Interacts with the Database.
- **Graphic Visualization:** Controlled by the TMS, It shows the traceability information in a graphical view.
- **Reporting System:** Controlled by the TMS. It produces different types of reports.

## 2. Components Interaction Graphic

The graphic labels the left side **Input Data**, the center **Database**, and the right side **Output Data**.

- UML Model -> Trace Link Ontology.
- Trace Link Ontology -> Database: "Import trace link ontology" and "RDF file -> database records".
- UML Model -> Database: "Systems Artifacts -> database records".
- Systems Engineer -> Database: "User Information -> database records".
- Database -> Website: "Provide information & relationship".
- Website -> Database: "Collect & Restore input data".
- Website <-> Data Visualization (unlabelled bidirectional arrow).
- Output Data labels: Website and Data Visualization.

## 3. UML Enumerations

### ArtifactType

`REQUIREMENT_SPEC`, `ARCHITECTURE_MODEL`, `SOURCE_CODE`, `TEST_CASE`, `HARDWARE_SPEC`, `SIMULATION_OUTPUT`, `DOCUMENT`, `INTERFACE_DEFINITION`

### TraceLinkKind

`SATISFIES`, `IMPLEMENTS`, `VERIFIES`, `DERIVES_FROM`, `REFINES`, `CONFLICTS_WITH`, `DEPENDS_ON`

### TraceStatus

`PROPOSED`, `VALID`, `BROKEN`, `OBSOLETE`

## 4. UML Classes, Attributes, and Operations

| Class | Kind / Parent | Attribute or operation | Data type / signature | Source note |
|---|---|---|---|---|
| StructuredTimestamp | Value object | year | Integer | 4-digit, e.g. 2026 |
| StructuredTimestamp | Value object | month | Integer | 1-12 |
| StructuredTimestamp | Value object | day | Integer | 1-31 |
| StructuredTimestamp | Value object | hour | Integer | 0-23 (24-h format) |
| StructuredTimestamp | Value object | minute | Integer | 0-59 |
| Stakeholder | Class | stakeholderId | String | unique identifier |
| Stakeholder | Class | name | String | full person name |
| Stakeholder | Class | title | String | job title |
| Stakeholder | Class | role | String | e.g. "Requirements Engineer", "Tester" |
| Stakeholder | Class | affiliation | String | company / department |
| Stakeholder | Class | contactId | String | email / user-account ID |
| Artifact | Abstract class | artifactId | String | global unique ID |
| Artifact | Abstract class | name | String | artifact display name |
| Artifact | Abstract class | locationURI | String | external tool/file URI |
| Artifact | Abstract class | description | String | short description |
| Version | Class | versionId | String | revision identifier |
| Version | Class | changeComment | String | what changed in this revision |
| TraceabilityLink | Class | linkId | String | unique trace link ID |
| TraceabilityLink | Class | kind | TraceLinkKind | enumeration |
| TraceabilityLink | Class | status | TraceStatus | enumeration |
| TraceEvidence | Class | evidenceId | String | evidence record ID |
| TraceEvidence | Class | rationale | String | justification for trace existence |
| TraceEvidence | Class | notes | String | free-form additional comments |
| TraceabilityRule | Class | ruleId | String | rule unique identifier |
| TraceabilityRule | Class | permittedLinkKinds | TraceLinkKind[] | array of enum values |
| TraceabilityRule | Class | isLinkValid | `(source: Artifact, target: Artifact) : Boolean` | operation |
| RequirementArtifact | Extends Artifact | priority | String | e.g. High / Medium / Low |
| ModelArtifact | Extends Artifact | modelingTool | String | tool name, e.g. Papyrus |
| CodeArtifact | Extends Artifact | language | String | programming language |
| TestArtifact | Extends Artifact | testType | String | unit, integration, system |
| HardwareArtifact | Extends Artifact | name | String | Shown explicitly in the class source/summary in addition to inherited `Artifact.name`. |
| HardwareArtifact | Extends Artifact | partNumber | String | hardware component identifier |
| DocumentArtifact | Extends Artifact | fileFormat | String | PDF, DOCX, MD |

Explicit inheritance relationships in the UML source:

```text
RequirementArtifact --|> Artifact
ModelArtifact --|> Artifact
CodeArtifact --|> Artifact
TestArtifact --|> Artifact
HardwareArtifact --|> Artifact
DocumentArtifact --|> Artifact
```

## 5. UML Associations and Stated Semantics

```text
' Artifact to Version: each version has its own structured timestamp; version created by a stakeholder
Artifact "1" -- "*" Version : has >>
Version "*" -- "1" StructuredTimestamp : createdAt >>
Version "*" -- "1" Stakeholder : createdBy >>

' Artifact is categorized by ArtifactType
Artifact "*" -- "1" ArtifactType : isOfType

' Requirement can have multiple stakeholders (authors, owners)
RequirementArtifact "*" -- "*" Stakeholder : involvesStakeholder >>

' Traceability link connects source and target artifacts (many-to-many)
Artifact "source" "*" -- "*" TraceabilityLink
Artifact "target" "*" -- "*" TraceabilityLink

' TraceEvidence: when evidence was recorded + who created it
TraceabilityLink "1" -- "*" TraceEvidence : supports >>
TraceEvidence "*" -- "1" StructuredTimestamp : recordedAt >>
TraceEvidence "*" -- "1" Stakeholder : createdBy >>

' TraceabilityRule references allowed artifact types
TraceabilityRule "*" -- "*" ArtifactType
```

## 6. Relational Database Table Design for Traceability Information

The source lists 19 tables in this order: `artifact_type`, `trace_link_kind`, `trace_status`, `stakeholder`, `structured_timestamp`, `artifact`, `artifact_requirement`, `artifact_model`, `artifact_code`, `artifact_test`, `artifact_hardware`, `artifact_document`, `artifact_version`, `traceability_link`, `trace_evidence`, `traceability_rule`, `rule_allowed_link_kind_junction`, `trace_rule_artifacttype_junction`, `req_stakeholder_junction`.

### Table 1: artifact_type

| Column | Data Type | Constraints | Description |
|---|---|---|---|
| artifact_type_id | INT | PRIMARY KEY, AUTO_INCREMENT | Surrogate unique identifier |
| type_name | VARCHAR(50) | NOT NULL, UNIQUE | REQUIREMENT_SPEC, ARCHITECTURE_MODEL, SOURCE_CODE, TEST_CASE, HARDWARE_SPEC, SIMULATION_OUTPUT, DOCUMENT, INTERFACE_DEFINITION |

### Table 2: trace_link_kind

| Column | Data Type | Constraints | Description |
|---|---|---|---|
| link_kind_id | INT | PRIMARY KEY, AUTO_INCREMENT | Surrogate unique identifier |
| kind_name | VARCHAR(30) | NOT NULL, UNIQUE | SATISFIES, IMPLEMENTS, VERIFIES, DERIVES_FROM, REFINES, CONFLICTS_WITH, DEPENDS_ON |

### Table 3: trace_status

| Column | Data Type | Constraints | Description |
|---|---|---|---|
| trace_status_id | INT | PRIMARY KEY, AUTO_INCREMENT | Surrogate unique identifier |
| status_name | VARCHAR(20) | NOT NULL, UNIQUE | PROPOSED, VALID, BROKEN, OBSOLETE |

### Table 4: stakeholder

| Column | Data Type | Constraints | Description |
|---|---|---|---|
| stakeholder_id | VARCHAR(64) | PRIMARY KEY | Maps UML stakeholderId |
| name | VARCHAR(100) | NOT NULL | Person full name |
| title | VARCHAR(100) | NULLABLE | Job title |
| role | VARCHAR(80) | NULLABLE | Project role, e.g. Requirements Engineer, Tester |
| affiliation | VARCHAR(120) | NULLABLE | Company or department |
| contact_id | VARCHAR(100) | UNIQUE, NULLABLE | Email or user account identifier |

### Table 5: structured_timestamp

| Column | Data Type | Constraints | Description |
|---|---|---|---|
| ts_id | INT | PRIMARY KEY, AUTO_INCREMENT | Unique timestamp record ID |
| Year | INT | NOT NULL | Four-digit calendar year |
| Month | INT | NOT NULL | Range 1-12 |
| Day | INT | NOT NULL | Range 1-31 |
| Hour | INT | NOT NULL | 24-hour format 0-23 |
| Minute | INT | NOT NULL | Range 0-59 |

### Table 6: artifact

| Column | Data Type | Constraints | Description |
|---|---|---|---|
| artifact_id | VARCHAR(64) | PRIMARY KEY | Maps UML artifactId |
| Name | VARCHAR(120) | NOT NULL | Artifact display name |
| location_uri | VARCHAR(255) | NOT NULL | External resource URI for files or tool resources |
| description | TEXT | NULLABLE | Free text description |
| artifact_type_id | INT | FOREIGN KEY REFERENCES artifact_type(artifact_type_id), NOT NULL | Foreign key to artifact classification |

### Table 7: artifact_requirement

| Column | Data Type | Constraints | Description |
|---|---|---|---|
| artifact_id | VARCHAR(64) | PRIMARY KEY, FOREIGN KEY REFERENCES artifact(artifact_id) | Links to base artifact record |
| priority | VARCHAR(20) | NULLABLE | Priority level, e.g. High, Medium, Low |

### Table 8: artifact_model

| Column | Data Type | Constraints | Description |
|---|---|---|---|
| artifact_id | VARCHAR(64) | PRIMARY KEY, FOREIGN KEY REFERENCES artifact(artifact_id) | Links to base artifact record |
| modeling_tool | VARCHAR(80) | NULLABLE | Name of modelling tool |

### Table 9: artifact_code

| Column | Data Type | Constraints | Description |
|---|---|---|---|
| artifact_id | VARCHAR(64) | PRIMARY KEY, FOREIGN KEY REFERENCES artifact(artifact_id) | Links to base artifact record |
| language | VARCHAR(50) | NULLABLE | Programming language name |

### Table 10: artifact_test

| Column | Data Type | Constraints | Description |
|---|---|---|---|
| artifact_id | VARCHAR(64) | PRIMARY KEY, FOREIGN KEY REFERENCES artifact(artifact_id) | Links to base artifact record |
| test_type | VARCHAR(50) | NULLABLE | Test category, e.g. unit, integration, system |

### Table 11: artifact_hardware

| Column | Data Type | Constraints | Description |
|---|---|---|---|
| artifact_id | VARCHAR(64) | PRIMARY KEY, FOREIGN KEY REFERENCES artifact(artifact_id) | Links to base artifact record |
| name | VARCHAR(120) | NOT NULL | Hardware-specific name attribute |
| part_number | VARCHAR(80) | NULLABLE | Hardware component part number |

### Table 12: artifact_document

| Column | Data Type | Constraints | Description |
|---|---|---|---|
| artifact_id | VARCHAR(64) | PRIMARY KEY, FOREIGN KEY REFERENCES artifact(artifact_id) | Links to base artifact record |
| file_format | VARCHAR(30) | NULLABLE | File format, e.g. PDF, DOCX, MD |

### Table 13: artifact_version

| Column | Data Type | Constraints | Description |
|---|---|---|---|
| version_id | VARCHAR(64) | PRIMARY KEY | Maps UML versionId |
| artifact_id | VARCHAR(64) | FOREIGN KEY REFERENCES artifact(artifact_id), NOT NULL | Parent artifact reference |
| change_comment | TEXT | NULLABLE | Notes describing changes in this revision |
| ts_created_at | INT | FOREIGN KEY REFERENCES structured_timestamp(ts_id), NOT NULL | Reference to creation timestamp |
| created_by_stakeholder_id | VARCHAR(64) | FOREIGN KEY REFERENCES stakeholder(stakeholder_id), NOT NULL | Stakeholder who created this version |

### Table 14: traceability_link

| Column | Data Type | Constraints | Description |
|---|---|---|---|
| link_id | VARCHAR(64) | PRIMARY KEY | Maps UML linkId |
| source_artifact_id | VARCHAR(64) | FOREIGN KEY REFERENCES artifact(artifact_id), NOT NULL | Source artifact of trace relation |
| target_artifact_id | VARCHAR(64) | FOREIGN KEY REFERENCES artifact(artifact_id), NOT NULL | Target artifact of trace relation |
| link_kind_id | INT | FOREIGN KEY REFERENCES trace_link_kind(link_kind_id), NOT NULL | Semantic relationship type |
| trace_status_id | INT | FOREIGN KEY REFERENCES trace_status(trace_status_id), NOT NULL | Trace validity status |

### Table 15: trace_evidence

| Column | Data Type | Constraints | Description |
|---|---|---|---|
| evidence_id | VARCHAR(64) | PRIMARY KEY | Maps UML evidenceId |
| trace_link_id | VARCHAR(64) | FOREIGN KEY REFERENCES traceability_link(link_id), NOT NULL | Parent trace link reference |
| rationale | TEXT | NULLABLE | Justification for creating this trace |
| notes | TEXT | NULLABLE | Supplementary free-form notes |
| ts_recorded_at | INT | FOREIGN KEY REFERENCES structured_timestamp(ts_id), NOT NULL | Time when evidence was captured |
| created_by_stakeholder_id | VARCHAR(64) | FOREIGN KEY REFERENCES stakeholder(stakeholder_id), NOT NULL | Author of this evidence record |

### Table 16: traceability_rule

| Column | Data Type | Constraints | Description |
|---|---|---|---|
| rule_id | VARCHAR(64) | PRIMARY KEY | Maps UML ruleId |
| rule_description | TEXT | NULLABLE | Human-readable explanation of rule logic |

### Table 17: rule_allowed_link_kind_junction

| Column | Data Type | Constraints |
|---|---|---|
| rule_id | VARCHAR(64) | FOREIGN KEY REFERENCES traceability_rule(rule_id), COMPOSITE PRIMARY KEY |
| link_kind_id | INT | FOREIGN KEY REFERENCES trace_link_kind(link_kind_id), COMPOSITE PRIMARY KEY |

### Table 18: trace_rule_artifacttype_junction

| Column | Data Type | Constraints |
|---|---|---|
| rule_id | VARCHAR(64) | FOREIGN KEY REFERENCES traceability_rule(rule_id), COMPOSITE PRIMARY KEY |
| artifact_type_id | INT | FOREIGN KEY REFERENCES artifact_type(artifact_type_id), COMPOSITE PRIMARY KEY |

### Table 19: req_stakeholder_junction

| Column | Data Type | Constraints |
|---|---|---|
| req_artifact_id | VARCHAR(64) | FOREIGN KEY REFERENCES artifact_requirement(artifact_id), COMPOSITE PRIMARY KEY |
| stakeholder_id | VARCHAR(64) | FOREIGN KEY REFERENCES stakeholder(stakeholder_id), COMPOSITE PRIMARY KEY |

## 7. Source-Preserved Repetitions and Variations

- The document contains two textual renderings and two screenshots of the UML model. The substantive class, enumeration, inheritance, and association content above consolidates those repetitions.
- One textual rendering declares subtype classes with `extends Artifact`; another expresses inheritance through the explicit `--|>` relationships shown above.
- The first textual UML rendering appends `>>` to the labelled `has`, `createdAt`, `createdBy`, `involvesStakeholder`, `supports`, and `recordedAt` associations as shown in Section 5; the second Mermaid rendering omits those trailing markers.
- `HardwareArtifact` explicitly contains `name : String` even though `Artifact` also contains `name : String`. Both are preserved above, as are the `artifact.Name` and `artifact_hardware.name` database columns.
- The UML `TraceabilityRule` contains `permittedLinkKinds` and `isLinkValid(source:Artifact, target:Artifact)`. The database separately contains `rule_description` plus the two rule junction tables exactly as listed.
- The framework describes Graphic Visualization and Reporting System only at the high level stated in Section 1; the source gives no report types, visual formats, or detailed behavior.

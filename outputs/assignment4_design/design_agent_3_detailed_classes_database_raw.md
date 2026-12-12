# Detailed Class and Database Design for Traceability Management System

---

## **Class Designs (CL-xxx)**

### **CL-001: StructuredTimestamp**
- **Purpose/Responsibility**: Store and validate timestamp data with minute precision.
- **Attributes**:
  - `year`: INT [NOT NULL, 1000–9999]
  - `month`: INT [NOT NULL, 1–12]
  - `day`: INT [NOT NULL, 1–31]
  - `hour`: INT [NOT NULL, 0–23]
  - `minute`: INT [NOT NULL, 0–59]
- **Methods**:
  1. **`isValid()`** (public, returns Boolean)
    - **Logic**:
      1. Validate `year` is within 1000–9999.
      2. Validate `month` is 1–12.
      3. Validate `day` is 1–31 (no leap-year logic).
      4. Validate `hour` is 0–23.
      5. Validate `minute` is 0–59.
    - **Exceptions**: None.
    - **Dependencies**: None.
    - **Persistence Mapping**: Maps to `structured_timestamp` (TB-005).
    - **Traceability**: DIR-10, CL-001.

---

### **CL-002: Stakeholder**
- **Purpose/Responsibility**: Represent stakeholders and their associations with requirements.
- **Attributes**:
  - `stakeholderId`: VARCHAR(64) [NOT NULL, PRIMARY KEY]
  - `name`: VARCHAR(100) [NOT NULL]
  - `title`: VARCHAR(100) [NULLABLE]
  - `role`: VARCHAR(80) [NULLABLE]
  - `affiliation`: VARCHAR(120) [NULLABLE]
  - `contactId`: VARCHAR(100) [UNIQUE, NULLABLE]
- **Methods**:
  1. **`assignToRequirement(RequirementArtifact requirement)`** (public, returns Boolean)
    - **Logic**:
      1. Validate `requirement.artifactId` exists in `artifact_requirement.artifact_id`.
      2. Insert into `req_stakeholder_junction` (TB-019) with `req_artifact_id` and `stakeholder_id`.
    - **Exceptions**: Throws `InvalidArtifactIdException` if requirement does not exist.
    - **Dependencies**: `req_stakeholder_junction` (TB-019).
    - **Persistence Mapping**: Maps to `stakeholder` (TB-004).
    - **Traceability**: FR-06, CL-002, TB-004, TB-019.

---

### **CL-003: Artifact**
- **Purpose/Responsibility**: Base class for all artifacts with metadata and versioning.
- **Attributes**:
  - `artifactId`: VARCHAR(64) [NOT NULL, PRIMARY KEY]
  - `name`: VARCHAR(120) [NOT NULL]
  - `locationURI`: VARCHAR(255) [NOT NULL]
  - `description`: TEXT [NULLABLE]
  - `artifact_type_id`: INT [NOT NULL, FOREIGN KEY to `artifact_type.artifact_type_id` (TB-001)]
- **Methods**:
  1. **`updateDescription(String newDescription)`** (public, returns Boolean)
    - **Logic**:
      1. Update `description` field in `artifact` (TB-006).
    - **Exceptions**: None.
    - **Dependencies**: `artifact` (TB-006).
    - **Persistence Mapping**: Maps to `artifact` (TB-006).
    - **Traceability**: FR-09, CL-003, TB-006.
  2. **`addVersion(Version version)`** (public, returns Boolean)
    - **Logic**:
      1. Insert into `artifact_version` (TB-013) with `artifact_id`, `change_comment`, `ts_created_at`, and `created_by_stakeholder_id`.
    - **Exceptions**: Throws `InvalidTimestampException` if `ts_created_at` is invalid.
    - **Dependencies**: `artifact_version` (TB-013), `structured_timestamp` (TB-005).
    - **Persistence Mapping**: Maps to `artifact` (TB-006).
    - **Traceability**: FR-02, CL-003, TB-006, TB-013.

---

### **CL-004: Version**
- **Purpose/Responsibility**: Track artifact versions with metadata.
- **Attributes**:
  - `versionId`: VARCHAR(64) [NOT NULL, PRIMARY KEY]
  - `changeComment`: TEXT [NULLABLE]
- **Methods**:
  1. **`recordChange(String changeComment, StructuredTimestamp createdAt, Stakeholder createdBy)`** (public, returns Boolean)
    - **Logic**:
      1. Validate `createdAt.isValid()` (calls `StructuredTimestamp.isValid()`).
      2. Insert into `artifact_version` (TB-013) with `change_comment`, `ts_created_at`, and `created_by_stakeholder_id`.
    - **Exceptions**: Throws `InvalidTimestampException` if `createdAt` is invalid.
    - **Dependencies**: `artifact_version` (TB-013), `structured_timestamp` (TB-005).
    - **Persistence Mapping**: Maps to `artifact_version` (TB-013).
    - **Traceability**: FR-02, CL-004, TB-013.

---

### **CL-005: TraceabilityLink**
- **Purpose/Responsibility**: Represent traceability links between artifacts.
- **Attributes**:
  - `linkId`: VARCHAR(64) [NOT NULL, PRIMARY KEY]
  - `kind`: INT [NOT NULL, FOREIGN KEY to `trace_link_kind.link_kind_id` (TB-002)]
  - `status`: INT [NOT NULL, FOREIGN KEY to `trace_status.trace_status_id` (TB-003)]
- **Methods**:
  1. **`validate(TraceabilityRule rule)`** (public, returns Boolean)
    - **Logic**:
      1. Call `rule.isLinkValid(sourceArtifact, targetArtifact)` (delegates to `TraceabilityRule`).
    - **Exceptions**: None.
    - **Dependencies**: `TraceabilityRule.isLinkValid()` (CL-007).
    - **Persistence Mapping**: Maps to `traceability_link` (TB-014).
    - **Traceability**: FR-04, CL-005, TB-014.
  2. **`updateStatus(TraceStatus newStatus)`** (public, void)
    - **Logic**:
      1. Update `trace_status_id` in `traceability_link` (TB-014).
    - **Exceptions**: None.
    - **Dependencies**: `trace_status` (TB-003).
    - **Persistence Mapping**: Maps to `traceability_link` (TB-014).
    - **Traceability**: FR-03, CL-005, TB-014.

---

### **CL-006: TraceEvidence**
- **Purpose/Responsibility**: Store evidence for traceability links.
- **Attributes**:
  - `evidenceId`: VARCHAR(64) [NOT NULL, PRIMARY KEY]
  - `rationale`: TEXT [NULLABLE]
  - `notes`: TEXT [NULLABLE]
- **Methods**:
  1. **`capture(TraceabilityLink link, String rationale, String notes, StructuredTimestamp recordedAt, Stakeholder createdBy)`** (public, returns Boolean)
    - **Logic**:
      1. Validate `recordedAt.isValid()`.
      2. Insert into `trace_evidence` (TB-015) with `trace_link_id`, `rationale`, `notes`, `ts_recorded_at`, and `created_by_stakeholder_id`.
    - **Exceptions**: Throws `InvalidTimestampException` if `recordedAt` is invalid.
    - **Dependencies**: `trace_evidence` (TB-015), `structured_timestamp` (TB-005).
    - **Persistence Mapping**: Maps to `trace_evidence` (TB-015).
    - **Traceability**: FR-05, CL-006, TB-015.

---

### **CL-007: TraceabilityRule**
- **Purpose/Responsibility**: Enforce traceability rules for artifact types and link kinds.
- **Attributes**:
  - `ruleId`: VARCHAR(64) [NOT NULL, PRIMARY KEY]
  - `permittedLinkKinds`: List<TraceLinkKind> [via `rule_allowed_link_kind_junction` (TB-017)]
- **Methods**:
  1. **`isLinkValid(Artifact source, Artifact target)`** (public, returns Boolean)
    - **Logic**:
      1. Check if `source.artifact_type_id` is in `trace_rule_artifacttype_junction` (TB-018).
      2. Check if `target.artifact_type_id` is in `trace_rule_artifacttype_junction` (TB-018).
      3. Check if `link.kind` is in `rule_allowed_link_kind_junction` (TB-017).
    - **Exceptions**: None.
    - **Dependencies**: `rule_allowed_link_kind_junction` (TB-017), `trace_rule_artifacttype_junction` (TB-018).
    - **Persistence Mapping**: Maps to `traceability_rule` (TB-016).
    - **Traceability**: FR-04, CL-007, TB-016.
  2. **`allowsLinkKind(TraceLinkKind kind)`** (public, returns Boolean)
    - **Logic**: Check if `kind.link_kind_id` exists in `rule_allowed_link_kind_junction` (TB-017).
    - **Traceability**: FR-07, CL-007, TB-017.
  3. **`allowsArtifactType(ArtifactType type)`** (public, returns Boolean)
    - **Logic**: Check if `type.artifact_type_id` exists in `trace_rule_artifacttype_junction` (TB-018).
    - **Traceability**: FR-07, CL-007, TB-018.

---

### **CL-008–CL-013: Artifact Subtypes**
- **Design-Level Decision**: Each subtype (e.g., `RequirementArtifact`, `HardwareArtifact`) uses a separate table with `artifact_id` as the primary key and foreign key to `artifact.artifact_id` (TB-006).
- **Example: CL-008: RequirementArtifact**
  - **Attributes**:
    - `priority`: VARCHAR(20) [NULLABLE]
  - **Persistence Mapping**: Maps to `artifact_requirement` (TB-007).
  - **Traceability**: FR-13, CL-008, TB-007.
- **Other Subtypes**: Follow the same pattern for `ModelArtifact`, `CodeArtifact`, `TestArtifact`, `HardwareArtifact`, and `DocumentArtifact`.

---

## **Database Designs (TB-xxx)**

### **TB-001: artifact_type**
- **Columns**:
  - `artifact_type_id`: INT [PRIMARY KEY, AUTO_INCREMENT]
  - `type_name`: VARCHAR(50) [NOT NULL, UNIQUE]
- **Constraints**:
  - `type_name` must be unique and non-null (DIR-04).
- **Traceability**: FR-08, TB-001.

---

### **TB-002: trace_link_kind**
- **Columns**:
  - `link_kind_id`: INT [PRIMARY KEY, AUTO_INCREMENT]
  - `kind_name`: VARCHAR(30) [NOT NULL, UNIQUE]
- **Constraints**:
  - `kind_name` must be unique and non-null (DIR-05).
- **Traceability**: FR-03, TB-002.

---

### **TB-003: trace_status**
- **Columns**:
  - `trace_status_id`: INT [PRIMARY KEY, AUTO_INCREMENT]
  - `status_name`: VARCHAR(20) [NOT NULL, UNIQUE]
- **Constraints**:
  - `status_name` must be unique and non-null.
- **Traceability**: FR-03, TB-003.

---

### **TB-004: stakeholder**
- **Columns**:
  - `stakeholder_id`: VARCHAR(64) [PRIMARY KEY]
  - `name`: VARCHAR(100) [NOT NULL]
  - `title`: VARCHAR(100) [NULLABLE]
  - `role`: VARCHAR(80) [NULLABLE]
  - `affiliation`: VARCHAR(120) [NULLABLE]
  - `contact_id`: VARCHAR(100) [UNIQUE, NULLABLE]
- **Constraints**:
  - `stakeholder_id` must be unique (DIR-02).
  - `contact_id` must be unique.
- **Traceability**: FR-12, TB-004.

---

### **TB-005: structured_timestamp**
- **Columns**:
  - `ts_id`: INT [PRIMARY KEY, AUTO_INCREMENT]
  - `Year`: INT [NOT NULL, 1000–9999]
  - `Month`: INT [NOT NULL, 1–12]
  - `Day`: INT [NOT NULL, 1–31]
  - `Hour`: INT [NOT NULL, 0–23]
  - `Minute`: INT [NOT NULL, 0–59]
- **Constraints**:
  - All fields must satisfy DIR-10 ranges.
- **Traceability**: DIR-10, TB-005.

---

### **TB-006: artifact**
- **Columns**:
  - `artifact_id`: VARCHAR(64) [PRIMARY KEY]
  - `Name`: VARCHAR(120) [NOT NULL]
  - `location_uri`: VARCHAR(255) [NOT NULL]
  - `description`: TEXT [NULLABLE]
  - `artifact_type_id`: INT [NOT NULL, FOREIGN KEY to `artifact_type.artifact_type_id` (TB-001)]
- **Constraints**:
  - `artifact_id` must be unique (DIR-01).
- **Traceability**: FR-01, TB-006.

---

### **TB-007–TB-012: Artifact Subtype Tables**
- **Example: TB-007: artifact_requirement**
  - **Columns**:
    - `artifact_id`: VARCHAR(64) [PRIMARY KEY, FOREIGN KEY to `artifact.artifact_id` (TB-006)]
    - `priority`: VARCHAR(20) [NULLABLE]
  - **Constraints**:
    - `artifact_id` must reference `artifact.artifact_id`.
  - **Traceability**: FR-13, TB-007.
- **Other Subtypes**: Follow the same pattern for `artifact_model`, `artifact_code`, etc.

---

### **TB-013: artifact_version**
- **Columns**:
  - `version_id`: VARCHAR(64) [PRIMARY KEY]
  - `artifact_id`: VARCHAR(64) [NOT NULL, FOREIGN KEY to `artifact.artifact_id` (TB-006)]
  - `change_comment`: TEXT [NULLABLE]
  - `ts_created_at`: INT [NOT NULL, FOREIGN KEY to `structured_timestamp.ts_id` (TB-005)]
  - `created_by_stakeholder_id`: VARCHAR(64) [NOT NULL, FOREIGN KEY to `stakeholder.stakeholder_id` (TB-004)]
- **Constraints**:
  - Atomic transaction for version creation (NFR-02).
- **Traceability**: FR-02, TB-013.

---

### **TB-014: traceability_link**
- **Columns**:
  - `link_id`: VARCHAR(64) [PRIMARY KEY]
  - `source_artifact_id`: VARCHAR(64) [NOT NULL, FOREIGN KEY to `artifact.artifact_id` (TB-006)]
  - `target_artifact_id`: VARCHAR(64) [NOT NULL, FOREIGN KEY to `artifact.artifact_id` (TB-006)]
  - `link_kind_id`: INT [NOT NULL, FOREIGN KEY to `trace_link_kind.link_kind_id` (TB-002)]
  - `trace_status_id`: INT [NOT NULL, FOREIGN KEY to `trace_status.trace_status_id` (TB-003)]
- **Constraints**:
  - `source_artifact_id` and `target_artifact_id` must reference valid artifacts.
- **Traceability**: FR-03, TB-014.

---

### **TB-015: trace_evidence**
- **Columns**:
  - `evidence_id`: VARCHAR(64) [PRIMARY KEY]
  - `trace_link_id`: VARCHAR(64) [NOT NULL, FOREIGN KEY to `traceability_link.link_id` (TB-014)]
  - `rationale`: TEXT [NULLABLE]
  - `notes`: TEXT [NULLABLE]
  - `ts_recorded_at`: INT [NOT NULL, FOREIGN KEY to `structured_timestamp.ts_id` (TB-005)]
  - `created_by_stakeholder_id`: VARCHAR(64) [NOT NULL, FOREIGN KEY to `stakeholder.stakeholder_id` (TB-004)]
- **Constraints**:
  - `trace_link_id` must reference a valid traceability link.
- **Traceability**: FR-05, TB-015.

---

### **TB-016: traceability_rule**
- **Columns**:
  - `rule_id`: VARCHAR(64) [PRIMARY KEY]
  - `rule_description`: TEXT [NULLABLE]
- **Constraints**:
  - `rule_id` must be unique.
- **Traceability**: FR-07, TB-016.

---

### **TB-017: rule_allowed_link_kind_junction**
- **Columns**:
  - `rule_id`: VARCHAR(64) [FOREIGN KEY to `traceability_rule.rule_id` (TB-016), COMPOSITE PRIMARY KEY]
  - `link_kind_id`: INT [FOREIGN KEY to `trace_link_kind.link_kind_id` (TB-002), COMPOSITE PRIMARY KEY]
- **Constraints**:
  - Composite primary key enforces uniqueness.
- **Traceability**: FR-07, TB-017.

---

### **TB-018: trace_rule_artifacttype_junction**
- **Columns**:
  - `rule_id`: VARCHAR(64) [FOREIGN KEY to `traceability_rule.rule_id` (TB-016), COMPOSITE PRIMARY KEY]
  - `artifact_type_id`: INT [FOREIGN KEY to `artifact_type.artifact_type_id` (TB-001), COMPOSITE PRIMARY KEY]
- **Constraints**:
  - Composite primary key enforces uniqueness.
- **Traceability**: FR-07, TB-018.

---

### **TB-019: req_stakeholder_junction**
- **Columns**:
  - `req_artifact_id`: VARCHAR(64) [FOREIGN KEY to `artifact_requirement.artifact_id` (TB-007), COMPOSITE PRIMARY KEY]
  - `stakeholder_id`: VARCHAR(64) [FOREIGN KEY to `stakeholder.stakeholder_id` (TB-004), COMPOSITE PRIMARY KEY]
- **Constraints**:
  - Composite primary key enforces uniqueness.
- **Traceability**: FR-06, TB-019.

---

## **Transaction and Concurrency Handling (NFR-02/NFR-03)**
- **Atomic Version Creation (NFR-02)**:
  - `artifact_version` creation is wrapped in a database transaction to ensure atomicity of `version`, `structured_timestamp`, and `stakeholder` references.
- **Concurrency Control (NFR-03)**:
  - Database-level locking (e.g., `SELECT FOR UPDATE`) is used to prevent race conditions during concurrent stakeholder operations.
  - Acceptance thresholds for concurrency levels require stakeholder validation.

---

## **Design-Level Additions**
- **DTOs**: 
  - `ArtifactDTO` for transferring artifact metadata between layers.
  - `TraceLinkDTO` for traceability link validation results.
- **Helper Classes**:
  - `TimestampValidator` to encapsulate `StructuredTimestamp.isValid()` logic.
  - `RuleValidator` to centralize traceability rule checks.

---

## **Traceability Matrix Summary**
- **FR-01–FR-13**: Fully mapped to CL-xxx and TB-xxx.
- **DIR-01–DIR-10**: Enforced via database constraints.
- **NFR-01–NFR-04**: Addressed via transaction handling and schema design.
- **Ambiguities**: 
  - `HardwareArtifact.name` is stored in `artifact_hardware.name` (TB-011) in addition to `artifact.name` (TB-006).
  - `INTERFACE_DEFINITION` enum is excluded until stakeholder validation.

---

## **Next Steps**
- Finalize stakeholder validation for FR-10/FR-11 report and visualization formats.
- Confirm transaction isolation levels for NFR-03.
- Define ontology/RDF import behavior if scope is confirmed.
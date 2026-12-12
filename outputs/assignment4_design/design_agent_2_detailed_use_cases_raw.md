# Detailed Use-Case Designs

## UC-001: Manage Artifacts
**Purpose**: Create, update, or delete artifact records with metadata.
**Mapped Requirements**: FR-01, FR-09, DIR-01, DIR-04
**Actors**: Systems Engineer
**Trigger**: Systems Engineer requests artifact management
**Preconditions**:
- Systems Engineer has authentication credentials
- Artifact type exists in artifact_type table (TB-001)

**Main Flow**:
1. Systems Engineer provides artifact metadata (ID, name, URI, description, type)
2. System validates artifact_type_id exists in TB-001
3. System creates/updates artifact record in TB-006
4. System returns confirmation

**Alternatives**:
- A1: Invalid artifact_type_id → Error (DIR-04)
- A2: Duplicate artifact_id → Error (DIR-01)

**Exceptions**:
- E1: Invalid artifact_id format
- E2: Database constraint violation

**Validation Rules**:
- artifact_type_id must reference valid TB-001 entry (DIR-04)
- artifact_id must be unique (DIR-01)

**Transaction Boundary**: Atomic create/update operation (NFR-01)

**Postconditions**:
- Artifact record exists in TB-006
- Description field updated if applicable (FR-09)

**Success State**: Artifact record stored/updated
**Failure State**: Error returned with validation details

**Emitted/Consumed Messages**:
- "Artifact created/updated" success message
- "Invalid artifact type" error message

**Persistence Effects**:
- TB-006 (artifact table)
- TB-001 (artifact_type table validation)

**Collaborating Classes**:
- CL-003 (Artifact)
- CL-001 (StructuredTimestamp for FR-09)

---

## UC-002: Manage Stakeholders
**Purpose**: Create, update, or delete stakeholder records.
**Mapped Requirements**: FR-12, DIR-02
**Actors**: Systems Engineer
**Trigger**: Systems Engineer requests stakeholder management
**Preconditions**:
- Systems Engineer has authentication credentials

**Main Flow**:
1. Systems Engineer provides stakeholder data (ID, name, title, role, etc.)
2. System validates stakeholder_id uniqueness (DIR-02)
3. System creates/updates stakeholder record in TB-004
4. System returns confirmation

**Alternatives**:
- A1: Duplicate stakeholder_id → Error (DIR-02)

**Exceptions**:
- E1: Invalid stakeholder_id format
- E2: Database constraint violation

**Validation Rules**:
- stakeholder_id must be unique (DIR-02)

**Transaction Boundary**: Atomic create/update operation (NFR-01)

**Postconditions**:
- Stakeholder record exists in TB-004

**Success State**: Stakeholder record stored/updated
**Failure State**: Error returned with validation details

**Emitted/Consumed Messages**:
- "Stakeholder created/updated" success message
- "Duplicate stakeholder ID" error message

**Persistence Effects**:
- TB-004 (stakeholder table)

**Collaborating Classes**:
- CL-002 (Stakeholder)

---

## UC-003: Maintain Traceability Rules
**Purpose**: Create, update, or delete traceability rules and their associations.
**Mapped Requirements**: FR-07, DIR-08
**Actors**: Systems Engineer
**Trigger**: Systems Engineer requests rule management
**Preconditions**:
- Systems Engineer has authentication credentials

**Main Flow**:
1. Systems Engineer provides rule data (ID, description)
2. System creates rule record in TB-016
3. Systems Engineer defines allowed link kinds and artifact types
4. System creates junction records in TB-017 and TB-018
5. System returns confirmation

**Alternatives**:
- A1: Duplicate rule_id → Error (DIR-08)

**Exceptions**:
- E1: Invalid rule_id format
- E2: Invalid link_kind_id or artifact_type_id

**Validation Rules**:
- rule_id must be unique (DIR-08)
- link_kind_id must reference valid TB-002 entry
- artifact_type_id must reference valid TB-001 entry

**Transaction Boundary**: Atomic rule creation/update (NFR-01)

**Postconditions**:
- Rule record exists in TB-016
- Junction records exist in TB-017 and TB-018

**Success State**: Rule and associations stored
**Failure State**: Error returned with validation details

**Emitted/Consumed Messages**:
- "Rule created/updated" success message
- "Invalid link kind/artifact type" error message

**Persistence Effects**:
- TB-016 (traceability_rule)
- TB-017 (rule_allowed_link_kind_junction)
- TB-018 (trace_rule_artifacttype_junction)

**Collaborating Classes**:
- CL-007 (TraceabilityRule)

---

## UC-004: Record Artifact Version
**Purpose**: Create artifact version records with timestamps and stakeholder references.
**Mapped Requirements**: FR-02, DIR-06, NFR-02
**Actors**: Systems Engineer
**Trigger**: Systems Engineer requests version recording
**Preconditions**:
- Artifact exists in TB-006
- Stakeholder exists in TB-004
- Timestamp exists in TB-005

**Main Flow**:
1. Systems Engineer provides version data (change_comment, timestamp, stakeholder)
2. System validates artifact_id exists in TB-006
3. System validates ts_created_at exists in TB-005
4. System validates created_by_stakeholder_id exists in TB-004
5. System creates version record in TB-013
6. System returns confirmation

**Alternatives**:
- A1: Invalid artifact_id → Error (DIR-06)
- A2: Invalid timestamp → Error (DIR-06)
- A3: Invalid stakeholder_id → Error (DIR-06)

**Exceptions**:
- E1: Database constraint violation
- E2: Transaction failure (NFR-02)

**Validation Rules**:
- artifact_id must reference valid TB-006 entry (DIR-06)
- ts_created_at must reference valid TB-005 entry (DIR-06)
- created_by_stakeholder_id must reference valid TB-004 entry (DIR-06)

**Transaction Boundary**: Atomic version creation (NFR-02)

**Postconditions**:
- Version record exists in TB-013

**Success State**: Version record stored
**Failure State**: Error returned with validation details

**Emitted/Consumed Messages**:
- "Version recorded" success message
- "Invalid reference" error message

**Persistence Effects**:
- TB-013 (artifact_version)
- TB-006 (artifact table validation)
- TB-004 (stakeholder table validation)
- TB-005 (structured_timestamp table validation)

**Collaborating Classes**:
- CL-004 (Version)
- CL-003 (Artifact)
- CL-002 (Stakeholder)
- CL-001 (StructuredTimestamp)

---

## UC-005: Check Timestamp
**Purpose**: Validate structured timestamp fields.
**Mapped Requirements**: DIR-10
**Actors**: Systems Engineer
**Trigger**: Systems Engineer requests timestamp validation
**Preconditions**:
- Timestamp exists in TB-005

**Main Flow**:
1. Systems Engineer provides timestamp ID
2. System retrieves timestamp from TB-005
3. System calls isValid() method on CL-001
4. System returns validation result

**Alternatives**:
- A1: Invalid timestamp fields → False result

**Exceptions**:
- E1: Invalid timestamp ID
- E2: Database constraint violation

**Validation Rules**:
- Year: 4-digit (DIR-10)
- Month: 1-12 (DIR-10)
- Day: 1-31 (DIR-10)
- Hour: 0-23 (DIR-10)
- Minute: 0-59 (DIR-10)

**Transaction Boundary**: None

**Postconditions**:
- Timestamp validation result returned

**Success State**: Valid timestamp fields
**Failure State**: Invalid timestamp fields

**Emitted/Consumed Messages**:
- "Timestamp valid" success message
- "Invalid timestamp fields" error message

**Persistence Effects**:
- TB-005 (structured_timestamp table validation)

**Collaborating Classes**:
- CL-001 (StructuredTimestamp)

---

## UC-006: Record Trace Evidence
**Purpose**: Create trace evidence records for traceability links.
**Mapped Requirements**: FR-05, DIR-07
**Actors**: Systems Engineer
**Trigger**: Systems Engineer requests evidence recording
**Preconditions**:
- Trace link exists in TB-014
- Stakeholder exists in TB-004
- Timestamp exists in TB-005

**Main Flow**:
1. Systems Engineer provides evidence data (rationale, notes, timestamp, stakeholder)
2. System validates trace_link_id exists in TB-014
3. System validates ts_recorded_at exists in TB-005
4. System validates created_by_stakeholder_id exists in TB-004
5. System creates evidence record in TB-015
6. System returns confirmation

**Alternatives**:
- A1: Invalid trace_link_id → Error (DIR-07)
- A2: Invalid timestamp → Error (DIR-07)
- A3: Invalid stakeholder_id → Error (DIR-07)

**Exceptions**:
- E1: Database constraint violation

**Validation Rules**:
- trace_link_id must reference valid TB-014 entry (DIR-07)
- ts_recorded_at must reference valid TB-005 entry (DIR-07)
- created_by_stakeholder_id must reference valid TB-004 entry (DIR-07)

**Transaction Boundary**: Atomic evidence creation (NFR-01)

**Postconditions**:
- Evidence record exists in TB-015

**Success State**: Evidence record stored
**Failure State**: Error returned with validation details

**Emitted/Consumed Messages**:
- "Evidence recorded" success message
- "Invalid reference" error message

**Persistence Effects**:
- TB-015 (trace_evidence)
- TB-014 (traceability_link table validation)
- TB-004 (stakeholder table validation)
- TB-005 (structured_timestamp table validation)

**Collaborating Classes**:
- CL-006 (TraceEvidence)
- CL-005 (TraceabilityLink)
- CL-002 (Stakeholder)
- CL-001 (StructuredTimestamp)

---

## UC-007: Create Trace Link
**Purpose**: Create traceability links between artifacts.
**Mapped Requirements**: FR-03, FR-04, DIR-03
**Actors**: Systems Engineer
**Trigger**: Systems Engineer requests link creation
**Preconditions**:
- Source and target artifacts exist in TB-006
- Link kind exists in TB-002

**Main Flow**:
1. Systems Engineer provides link data (source, target, kind, status)
2. System validates source_artifact_id exists in TB-006
3. System validates target_artifact_id exists in TB-006
4. System validates link_kind_id exists in TB-002
5. System calls isLinkValid() on CL-007
6. If valid, system creates link record in TB-014
7. System returns confirmation

**Alternatives**:
- A1: Invalid source_artifact_id → Error (DIR-03)
- A2: Invalid target_artifact_id → Error (DIR-03)
- A3: Invalid link_kind_id → Error (DIR-03)
- A4: Invalid link → Error (FR-04)

**Exceptions**:
- E1: Database constraint violation
- E2: Invalid link validation (FR-04)

**Validation Rules**:
- source_artifact_id must reference valid TB-006 entry (DIR-03)
- target_artifact_id must reference valid TB-006 entry (DIR-03)
- link_kind_id must reference valid TB-002 entry (DIR-03)
- isLinkValid() must return true (FR-04)

**Transaction Boundary**: Atomic link creation (NFR-01)

**Postconditions**:
- Trace link record exists in TB-014 if valid

**Success State**: Valid trace link stored
**Failure State**: Error returned with validation details

**Emitted/Consumed Messages**:
- "Link created" success message
- "Invalid link" error message

**Persistence Effects**:
- TB-014 (traceability_link)
- TB-006 (artifact table validation)
- TB-002 (trace_link_kind table validation)

**Collaborating Classes**:
- CL-005 (TraceabilityLink)
- CL-007 (TraceabilityRule)
- CL-003 (Artifact)

---

## UC-008: Validate Trace Link
**Purpose**: Validate traceability link against rules.
**Mapped Requirements**: FR-04
**Actors**: Systems Engineer
**Trigger**: Systems Engineer requests link validation
**Preconditions**:
- Trace link exists in TB-014

**Main Flow**:
1. Systems Engineer provides link ID
2. System retrieves link from TB-014
3. System calls isLinkValid() on CL-007
4. System returns validation result

**Alternatives**:
- A1: Invalid link → False result

**Exceptions**:
- E1: Invalid link ID
- E2: Database constraint violation

**Validation Rules**:
- isLinkValid() must return true (FR-04)

**Transaction Boundary**: None

**Postconditions**:
- Link validation result returned

**Success State**: Valid link
**Failure State**: Invalid link

**Emitted/Consumed Messages**:
- "Link valid" success message
- "Invalid link" error message

**Persistence Effects**: None

**Collaborating Classes**:
- CL-005 (TraceabilityLink)
- CL-007 (TraceabilityRule)

---

## UC-009: Check Rule Eligibility
**Purpose**: Validate if rule allows specific link kind or artifact type.
**Mapped Requirements**: FR-07
**Actors**: Systems Engineer
**Trigger**: Systems Engineer requests rule eligibility check
**Preconditions**:
- Rule exists in TB-016

**Main Flow**:
1. Systems Engineer provides rule ID and check type (kind or type)
2. System retrieves rule from TB-016
3. If checking kind, system calls allowsLinkKind() on CL-007
4. If checking type, system calls allowsArtifactType() on CL-007
5. System returns eligibility result

**Alternatives**:
- A1: Invalid rule → False result

**Exceptions**:
- E1: Invalid rule ID
- E2: Database constraint violation

**Validation Rules**:
- Rule must have corresponding junction records (FR-07)

**Transaction Boundary**: None

**Postconditions**:
- Eligibility result returned

**Success State**: Rule allows specified kind/type
**Failure State**: Rule does not allow specified kind/type

**Emitted/Consumed Messages**:
- "Rule allows" success message
- "Rule does not allow" error message

**Persistence Effects**: None

**Collaborating Classes**:
- CL-007 (TraceabilityRule)

---

## UC-010: Review Trace History
**Purpose**: Retrieve artifact version history.
**Mapped Requirements**: FR-02
**Actors**: Systems Engineer
**Trigger**: Systems Engineer requests version history
**Preconditions**:
- Artifact exists in TB-006

**Main Flow**:
1. Systems Engineer provides artifact ID
2. System validates artifact_id exists in TB-006
3. System retrieves all versions from TB-013
4. System returns version history

**Alternatives**:
- A1: No versions found → Empty result

**Exceptions**:
- E1: Invalid artifact ID
- E2: Database constraint violation

**Validation Rules**:
- artifact_id must reference valid TB-006 entry

**Transaction Boundary**: None

**Postconditions**:
- Version history returned

**Success State**: Version history retrieved
**Failure State**: Error returned with validation details

**Emitted/Consumed Messages**:
- "Version history retrieved" success message
- "No versions found" message

**Persistence Effects**:
- TB-013 (artifact_version)
- TB-006 (artifact table validation)

**Collaborating Classes**:
- CL-004 (Version)
- CL-003 (Artifact)

---

## UC-011: View Graphical Trace
**Purpose**: Generate graphical visualization of artifacts and trace links.
**Mapped Requirements**: FR-11
**Actors**: Systems Engineer
**Trigger**: Systems Engineer requests visualization
**Preconditions**:
- Artifacts and links exist in TB-006 and TB-014

**Main Flow**:
1. Systems Engineer requests visualization
2. System retrieves artifacts from TB-006
3. System retrieves links from TB-014
4. System generates graphical representation
5. System displays visualization

**Alternatives**:
- A1: No artifacts/links found → Empty visualization

**Exceptions**:
- E1: Data retrieval failure
- E2: Visualization generation failure

**Validation Rules**:
- Artifacts and links must exist in database

**Transaction Boundary**: None

**Postconditions**:
- Graphical visualization displayed

**Success State**: Visualization generated
**Failure State**: Error returned with details

**Emitted/Consumed Messages**:
- "Graphical trace generated" success message
- "No data available" message

**Persistence Effects**: None

**Collaborating Classes**: None

---

## UC-012: Retrieve Trace Data
**Purpose**: Filter artifacts by type.
**Mapped Requirements**: FR-08
**Actors**: Systems Engineer
**Trigger**: Systems Engineer requests artifact retrieval
**Preconditions**:
- Artifact type exists in TB-001

**Main Flow**:
1. Systems Engineer provides artifact_type_id
2. System validates artifact_type_id exists in TB-001
3. System retrieves artifacts from TB-006
4. System returns filtered artifacts

**Alternatives**:
- A1: No artifacts found → Empty result

**Exceptions**:
- E1: Invalid artifact_type_id
- E2: Database constraint violation

**Validation Rules**:
- artifact_type_id must reference valid TB-001 entry

**Transaction Boundary**: None

**Postconditions**:
- Filtered artifacts returned

**Success State**: Artifacts retrieved
**Failure State**: Error returned with validation details

**Emitted/Consumed Messages**:
- "Artifacts retrieved" success message
- "No artifacts found" message

**Persistence Effects**:
- TB-006 (artifact)
- TB-001 (artifact_type table validation)

**Collaborating Classes**:
- CL-003 (Artifact)
- CL-001 (ArtifactType)

---

## UC-013: Generate Traceability Report
**Purpose**: Generate traceability report with artifact, link, and evidence data.
**Mapped Requirements**: FR-10
**Actors**: Systems Engineer
**Trigger**: Systems Engineer requests report generation
**Preconditions**:
- Artifacts, links, and evidence exist in TB-006, TB-014, TB-015

**Main Flow**:
1. Systems Engineer requests report
2. System retrieves artifacts from TB-006
3. System retrieves links from TB-014
4. System retrieves evidence from TB-015
5. System aggregates data into report format
6. System returns report

**Alternatives**:
- A1: No data found → Empty report

**Exceptions**:
- E1: Data retrieval failure
- E2: Report generation failure

**Validation Rules**:
- Data must exist in database

**Transaction Boundary**: None

**Postconditions**:
- Traceability report generated

**Success State**: Report generated
**Failure State**: Error returned with details

**Emitted/Consumed Messages**:
- "Traceability report generated" success message
- "No data available" message

**Persistence Effects**: None

**Collaborating Classes**: None
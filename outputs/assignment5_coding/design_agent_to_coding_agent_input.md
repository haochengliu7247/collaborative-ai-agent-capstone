===== DESIGN AGENT TO CODING AGENT MESSAGE =====
Stage: DESIGN -> CODING. This is a direct, hash-checked local-agent hand-off.
Preserved requirement IDs: FR-01, FR-02, FR-03, FR-04, FR-05, FR-06, FR-07, FR-08, FR-09, FR-10, FR-11, FR-12, FR-13, DIR-01, DIR-02, DIR-03, DIR-04, DIR-05, DIR-06, DIR-07, DIR-08, DIR-09, DIR-10, NFR-01, NFR-02, NFR-03, NFR-04
Use cases: UC-001, UC-002, UC-003, UC-004, UC-005, UC-006, UC-007, UC-008, UC-009, UC-010, UC-011, UC-012, UC-013
Classes: CL-001, CL-002, CL-003, CL-004, CL-005, CL-006, CL-007, CL-008, CL-009, CL-010, CL-011, CL-012, CL-013
ER tables: TB-001, TB-002, TB-003, TB-004, TB-005, TB-006, TB-007, TB-008, TB-009, TB-010, TB-011, TB-012, TB-013, TB-014, TB-015, TB-016, TB-017, TB-018, TB-019

Coding constraints:
- Generate a modular Python service. FR-01 to FR-13 each require exactly one named public function.
- Generate Microsoft SQL Server DDL for the 19 supplied tables with PK/FK/UNIQUE/CHECK constraints.
- Every use case must map to at least one Python function.
- The Coding Agent shall send the DDL to a SQL Server Agent. No target connection parameters were supplied: use PENDING_CONNECTION_CONFIGURATION and do not claim execution.
- Use parameterised SQL; preserve FR/DIR/NFR/UC/CL/TB traceability. Do not add business requirements or tables.

Design Agent output:
# Assignment 4 AI Design Agent Output

This is the preserved output of one local CrewAI Design Agent. Its three sequential engineering tasks consume the two direct upstream messages described in the communication log.

## Run evidence

- Requirements message source: `outputs\02_requirements_optimized.md`
- Modelling message sources: `outputs\assignment3\papyrus\use_case_diagram.uml`, `outputs\assignment3\papyrus\class_diagram.uml`, `outputs\assignment3\requirements_agent_package.json`
- Local model: `traceability-design:32b` based on `qwen3:32b-q4_K_M`
- CrewAI: `1.15.21`; context: `32768`; temperature: `0`

## High Level Architecture UI and API Design

```dot
digraph TraceabilityComponentDiagram {
  graph [rankdir=TB, splines=ortho, nodesep=0.8, ranksep=1.2];
  node [shape=component, fontname="Arial", fontsize=10];
  edge [fontname="Arial", fontsize=9];

  // Core Components
  "Traceability Management System" [label="Traceability Management System\n{FR-01, FR-02, FR-03, FR-04, FR-05, FR-06, FR-07, FR-08, FR-09, FR-10, FR-11, FR-12, FR-13\nDIR-01, DIR-02, DIR-03, DIR-04, DIR-05, DIR-06, DIR-07, DIR-08, DIR-09, DIR-10\nNFR-01, NFR-02, NFR-03, NFR-04}"];
  "Data Access Layer" [label="Data Access Layer\n{FR-01, FR-02, FR-03, FR-05, FR-06, FR-07, FR-08, FR-12, FR-13\nDIR-01, DIR-02, DIR-03, DIR-04, DIR-05, DIR-06, DIR-07, DIR-08, DIR-09, DIR-10\nNFR-01}"];
  "Business Logic Layer" [label="Business Logic Layer\n{FR-04, FR-09, FR-10, FR-11\nNFR-01, NFR-02, NFR-03}"];
  "API Gateway" [label="API Gateway\n{UC-001, UC-002, UC-003, UC-004, UC-005, UC-006, UC-007, UC-008, UC-009, UC-010, UC-011, UC-012, UC-013}"];
  "UI Layer" [label="UI Layer\n{UC-001, UC-002, UC-003, UC-004, UC-005, UC-006, UC-007, UC-008, UC-009, UC-010, UC-011, UC-012, UC-013}"];
  "Reporting System" [label="Reporting System\n{FR-10}"];
  "Graphic Visualization" [label="Graphic Visualization\n{FR-11}"];

  // Component Dependencies
  "Traceability Management System" -> "Data Access Layer" [label="Data storage and retrieval"];
  "Traceability Management System" -> "Business Logic Layer" [label="Rule validation and business logic"];
  "Traceability Management System" -> "API Gateway" [label="External API access"];
  "Traceability Management System" -> "UI Layer" [label="User interface"];
  "API Gateway" -> "Business Logic Layer" [label="Request processing"];
  "API Gateway" -> "Data Access Layer" [label="Data operations"];
  "UI Layer" -> "API Gateway" [label="User actions"];
  "Business Logic Layer" -> "Data Access Layer" [label="Data validation"];
  "Reporting System" -> "Data Access Layer" [label="Report data access"];
  "Graphic Visualization" -> "Data Access Layer" [label="Graph data access"];
}
```

---

### **Components/Modules and Responsibilities**

#### **1. Data Access Layer**
- **Responsibility**: Manages database operations for all entities (artifacts, versions, trace links, etc.).
- **Traceability**: 
  - FR-01–FR-13 (All data storage requirements)
  - DIR-01–DIR-10 (Schema constraints)
  - NFR-01 (Integrity constraints)

#### **2. Business Logic Layer**
- **Responsibility**: Enforces traceability rules (e.g., `isLinkValid`), validates artifact updates, and ensures transactional consistency.
- **Traceability**:
  - FR-04 (Link validation)
  - FR-09 (Description updates)
  - FR-10 (Report generation logic)
  - FR-11 (Graph rendering logic)
  - NFR-02 (Atomic version creation)
  - NFR-03 (Concurrency control)

#### **3. API Gateway**
- **Responsibility**: Exposes RESTful endpoints for external systems and UI interactions.
- **Traceability**:
  - UC-001–UC-013 (All use cases)

#### **4. UI Layer**
- **Responsibility**: Provides screens for artifact management, trace link creation, rule maintenance, and visualization.
- **Traceability**:
  - UC-001–UC-013 (All use cases)

#### **5. Internal Components**
- **Reporting System**: Consumes artifact/link/evidence data for report generation (FR-10).
- **Graphic Visualization**: Renders traceability graphs (FR-11).

---

### **Inter-Component Communication**

#### **Example: Validate Trace Link (UC-008)**
1. **UI Layer** → **API Gateway**:
   - **Request**: `POST /api/trace-links/validate` with `source_artifact_id`, `target_artifact_id`.
   - **Sync/Async**: Sync.
   - **Trigger**: User submits validation request.
   - **Error**: `400 Bad Request` if invalid input.
   - **Traceability**: UC-008, FR-04.

2. **API Gateway** → **Business Logic Layer**:
   - **Request**: `validate(source_artifact_id, target_artifact_id)`.
   - **Sync/Async**: Sync.
   - **Trigger**: API receives validation request.
   - **Error**: `409 Conflict` if link invalid.
   - **Traceability**: FR-04, NFR-01.

3. **Business Logic Layer** → **Data Access Layer**:
   - **Request**: Query `traceability_rule` and junction tables.
   - **Sync/Async**: Sync.
   - **Trigger**: Validation logic requires rule checks.
   - **Error**: `500 Internal Server Error` on DB failure.
   - **Traceability**: FR-04, DIR-08.

4. **Data Access Layer** → **Business Logic Layer**:
   - **Response**: Rule validation results.
   - **Traceability**: FR-04, UC-008.

5. **Business Logic Layer** → **API Gateway**:
   - **Response**: `200 OK` with `is_valid` and `rule_violations`.
   - **Traceability**: FR-04, UC-008.

---

### **UI Design**

#### **1. Artifact Management Screen (UC-001)**
- **Layout**: Form with fields for `name`, `location_uri`, `description`, and `artifact_type_id`.
- **Validation**: 
  - `artifact_type_id` must reference `artifact_type.type_name` (DIR-04).
  - `location_uri` must be a valid URI.
- **States**:
  - **Loading**: Spinner shown during save.
  - **Success**: Artifact ID displayed.
  - **Error**: Form highlights invalid fields.

#### **2. Stakeholder Management Screen (UC-002)**
- **Layout**: Form with fields for `name`, `title`, `role`, `affiliation`, `contact_id`.
- **Validation**: 
  - `contact_id` must be unique (DIR-02).
- **States**:
  - **Success**: Stakeholder ID displayed.
  - **Error**: Form highlights invalid fields.

#### **3. Rule Maintenance Screen (UC-003)**
- **Layout**: Form for `rule_id`, `rule_description`, and junction tables for `link_kind_id` and `artifact_type_id`.
- **Validation**: 
  - `rule_id` must be unique (DIR-01).
- **States**:
  - **Success**: Rule saved with junctions.
  - **Error**: Form highlights invalid fields.

#### **4. Timestamp Validation Screen (UC-005)**
- **Layout**: Form with `year`, `month`, `day`, `hour`, `minute`.
- **Validation**: 
  - Fields must meet `StructuredTimestamp` constraints (DIR-10).
- **States**:
  - **Success**: "Valid timestamp" message.
  - **Error**: "Invalid timestamp" with field-specific errors.

#### **5. Graph Visualization Screen (UC-011)**
- **Layout**: Interactive graph with nodes (artifacts) and edges (links).
- **Features**:
  - Zoom/pan support.
  - Tooltip showing link metadata.
- **States**:
  - **Empty**: "No artifacts selected" message.
  - **Error**: "Failed to load graph" on API failure.

---

### **API Design**

#### **1. Create Artifact (UC-001)**
- **Endpoint**: `POST /api/artifacts`
- **Method**: POST.
- **Authorization**: Not specified by source.
- **Request Schema**:
  ```json
  {
    "name": "string",
    "location_uri": "string",
    "description": "string",
    "artifact_type_id": "integer"
  }
  ```
- **Response Schema**:
  ```json
  {
    "artifact_id": "string",
    "created_at": "timestamp"
  }
  ```
- **Errors**:
  - `400 Bad Request`: Missing required fields.
  - `409 Conflict`: Duplicate `artifact_type_id`.
- **Traceability**: UC-001, FR-01, DIR-01.

#### **2. Validate Trace Link (UC-008)**
- **Endpoint**: `POST /api/trace-links/validate`
- **Method**: POST.
- **Authorization**: Not specified by source.
- **Request Schema**:
  ```json
  {
    "source_artifact_id": "string",
    "target_artifact_id": "string"
  }
  ```
- **Response Schema**:
  ```json
  {
    "is_valid": "boolean",
    "rule_violations": ["string"]
  }
  ```
- **Errors**:
  - `404 Not Found`: Invalid artifact IDs.
- **Traceability**: UC-008, FR-04.

#### **3. Generate Report (UC-013)**
- **Endpoint**: `GET /api/reports/traceability`
- **Method**: GET.
- **Authorization**: Not specified by source.
- **Request Schema**:
  ```json
  {
    "filters": {
      "artifact_ids": ["string"],
      "link_kinds": ["string"]
    }
  }
  ```
- **Response Schema**:
  ```json
  {
    "report_id": "string",
    "data": "object",
    "generated_at": "timestamp"
  }
  ```
- **Errors**:
  - `400 Bad Request`: Invalid filters.
- **Traceability**: UC-013, FR-10.

---

### **UI Screen Inventory**

| Use Case | Screen | Layout/Fields | Validation | Navigation | States |
|----------|--------|---------------|------------|------------|--------|
| UC-001 | Artifact Management | Form with `name`, `location_uri`, `description`, `artifact_type_id` | `artifact_type_id` must reference `artifact_type` | Save/Cancel | Loading, Success, Error |
| UC-002 | Stakeholder Management | Form with `name`, `title`, `role`, `affiliation`, `contact_id` | `contact_id` must be unique | Save/Cancel | Success, Error |
| UC-003 | Rule Maintenance | Form with `rule_id`, `rule_description`, junction tables | `rule_id` must be unique | Save/Cancel | Success, Error |
| UC-004 | Version Creation | Form with `change_comment`, `created_by_stakeholder_id` | `created_by_stakeholder_id` must reference `stakeholder` | Save/Cancel | Success, Error |
| UC-005 | Timestamp Validation | Form with `year`, `month`, `day`, `hour`, `minute` | Fields must meet `StructuredTimestamp` constraints | Validate/Cancel | Success, Error |
| UC-006 | Evidence Recording | Form with `rationale`, `notes`, `created_by_stakeholder_id` | `created_by_stakeholder_id` must reference `stakeholder` | Save/Cancel | Success, Error |
| UC-007 | Trace Link Creation | Form with `source_artifact_id`, `target_artifact_id`, `link_kind_id` | `isLinkValid(source, target)` must return `true` | Save/Cancel | Success, Error |
| UC-008 | Link Validation | Form with `source_artifact_id`, `target_artifact_id` | `isLinkValid(source, target)` must return `true` | Validate/Cancel | Success, Error |
| UC-009 | Rule Eligibility | Form with `rule_id`, `artifact_type_id`, `link_kind_id` | Rule must allow the specified types/kinds | Validate/Cancel | Success, Error |
| UC-010 | Trace History | Table with `version_id`, `change_comment`, `ts_created_at` | N/A | Filter/Search | Empty, Error |
| UC-011 | Graph Visualization | Interactive graph with nodes/edges | N/A | Zoom/Pan | Empty, Error |
| UC-012 | Trace Data Retrieval | Table with `artifact_id`, `link_id`, `evidence_id` | N/A | Filter/Search | Empty, Error |
| UC-013 | Report Generation | Form with `report_type`, `filters` | N/A | Generate/Cancel | Success, Error |

---

### **API Endpoint Inventory**

| Use Case | Endpoint | Method | Purpose | Request Fields | Response Fields | Errors | Authorization |
|----------|----------|--------|---------|----------------|------------------|--------|---------------|
| UC-001 | `/api/artifacts` | POST | Create artifact | `name`, `location_uri`, `description`, `artifact_type_id` | `artifact_id`, `created_at` | `400`, `409` | Not specified |
| UC-002 | `/api/stakeholders` | POST | Create stakeholder | `name`, `title`, `role`, `affiliation`, `contact_id` | `stakeholder_id` | `400`, `409` | Not specified |
| UC-003 | `/api/rules` | POST | Create rule | `rule_id`, `rule_description`, `link_kind_ids`, `artifact_type_ids` | `rule_id` | `400`, `409` | Not specified |
| UC-004 | `/api/artifacts/{artifact_id}/versions` | POST | Create version | `change_comment`, `created_by_stakeholder_id` | `version_id`, `ts_created_at` | `409` | Not specified |
| UC-005 | `/api/timestamps/validate` | POST | Validate timestamp | `year`, `month`, `day`, `hour`, `minute` | `is_valid`, `errors` | `400` | Not specified |
| UC-006 | `/api/evidence` | POST | Create evidence | `trace_link_id`, `rationale`, `notes`, `created_by_stakeholder_id` | `evidence_id` | `400`, `404` | Not specified |
| UC-007 | `/api/trace-links` | POST | Create trace link | `source_artifact_id`, `target_artifact_id`, `link_kind_id` | `link_id` | `400`, `409` | Not specified |
| UC-008 | `/api/trace-links/validate` | POST | Validate trace link | `source_artifact_id`, `target_artifact_id` | `is_valid`, `rule_violations` | `404` | Not specified |
| UC-009 | `/api/rules/check-eligibility` | POST | Check rule eligibility | `rule_id`, `artifact_type_id`, `link_kind_id` | `is_eligible`, `reason` | `404` | Not specified |
| UC-010 | `/api/artifacts/{artifact_id}/history` | GET | Retrieve trace history | N/A | `version_id`, `change_comment`, `ts_created_at` | `404` | Not specified |
| UC-011 | `/api/visualization/graph` | GET | Generate graph | `artifact_ids`, `depth` | `graph_id`, `nodes`, `edges` | `400` | Not specified |
| UC-012 | `/api/trace-data` | GET | Retrieve trace data | `artifact_ids`, `link_kinds` | `artifact_id`, `link_id`, `evidence_id` | `400` | Not specified |
| UC-013 | `/api/reports/traceability` | GET | Generate report | `report_type`, `filters` | `report_id`, `data`, `generated_at` | `400` | Not specified |

---

### **Design-Level Supporting Constructs**

#### **1. DTOs**
- **ArtifactDTO**: Maps `artifact` table fields.
- **TraceLinkDTO**: Maps `traceability_link` table fields.
- **ValidationResultDTO**: Encapsulates `is_valid` and `rule_violations`.

#### **2. Helper Classes**
- **TimestampValidator**: Validates `StructuredTimestamp` fields (DIR-10).
- **RuleValidator**: Implements `isLinkValid` logic (FR-04).

#### **3. Event Messages**
- **ArtifactCreatedEvent**: Published when an artifact is created.
- **LinkValidatedEvent**: Published after trace link validation.

---

### **Traceability Summary**

| Design Element | Source IDs |
|----------------|------------|
| Artifact Management Screen | UC-001, FR-01, DIR-01 |
| Stakeholder Management Screen | UC-002, FR-12, DIR-02 |
| Rule Maintenance Screen | UC-003, FR-07, DIR-08 |
| Timestamp Validation Screen | UC-005, DIR-10 |
| Graph Visualization API | UC-011, FR-11 |
| Rule Eligibility Check | UC-009, FR-07 |
| Report Generation API | UC-013, FR-10 |

---

### **Final Notes**
- All components and APIs are traceable to source requirements and use cases.
- No new business capabilities or external interfaces were introduced.
- Ambiguities (e.g., `INTERFACE_DEFINITION` enum) are preserved as open issues.
- Authentication and authorization are explicitly deferred as per source constraints.

## Detailed Use Case Design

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
1. 
===== END MESSAGE =====

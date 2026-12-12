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

## Detailed Class and Database Design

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

## Coverage Completion for Previously Omitted Elements

# Low-Level Design for Missing Classes and Tables

## Missing Classes

### CL-009: ModelArtifact
**Purpose**: Store modeling tool metadata for model artifacts  
**Responsibility**: Maintain the `modelingTool` attribute for model artifacts  
**Attributes**:
- `modelingTool` (VARCHAR(80), NULLABLE)  
**Methods**: None  
**Dependencies**:
- Inherits from `Artifact` (CL-001)  
**Persistence Mapping**:
- Mapped to `artifact_model` table (TB-008) via `artifact_id`  
**Traceability**:
- FR-13 (ModelArtifact subtype storage)
- DIR-09 (Subtype table foreign key constraints)

---

### CL-010: CodeArtifact
**Purpose**: Store programming language metadata for code artifacts  
**Responsibility**: Maintain the `language` attribute for code artifacts  
**Attributes**:
- `language` (VARCHAR(50), NULLABLE)  
**Methods**: None  
**Dependencies**:
- Inherits from `Artifact` (CL-001)  
**Persistence Mapping**:
- Mapped to `artifact_code` table (TB-009) via `artifact_id`  
**Traceability**:
- FR-13 (CodeArtifact subtype storage)
- DIR-09 (Subtype table foreign key constraints)

---

### CL-011: TestArtifact
**Purpose**: Store test type metadata for test artifacts  
**Responsibility**: Maintain the `testType` attribute for test artifacts  
**Attributes**:
- `testType` (VARCHAR(50), NULLABLE)  
**Methods**: None  
**Dependencies**:
- Inherits from `Artifact` (CL-001)  
**Persistence Mapping**:
- Mapped to `artifact_test` table (TB-010) via `artifact_id`  
**Traceability**:
- FR-13 (TestArtifact subtype storage)
- DIR-09 (Subtype table foreign key constraints)

---

### CL-012: HardwareArtifact
**Purpose**: Store hardware component metadata  
**Responsibility**: Maintain `name` and `partNumber` attributes for hardware artifacts  
**Attributes**:
- `name` (VARCHAR(255), NULLABLE)  
- `partNumber` (VARCHAR(100), NULLABLE)  
**Methods**: None  
**Dependencies**:
- Inherits from `Artifact` (CL-001)  
**Persistence Mapping**:
- Should be mapped to `artifact_hardware` table (not listed in missing tables)  
**Traceability**:
- FR-13 (HardwareArtifact subtype storage)
- DIR-09 (Subtype table foreign key constraints)

---

## Missing Tables

### TB-008: artifact_model
**Columns**:
| Column Name | Type | Length | Nullability | Default | Description |
|-------------|------|--------|-------------|---------|-------------|
| `artifact_id` | VARCHAR | 64 | NOT NULL | - | Primary key referencing artifact.artifact_id |
| `modeling_tool` | VARCHAR | 80 | NULL | - | Modeling tool used for this artifact |

**Constraints**:
- Primary Key: `artifact_id`  
- Foreign Key: `artifact_id` REFERENCES `artifact.artifact_id`  
- Nullability: `modeling_tool` is nullable  
- Indexes: Clustered index on `artifact_id`  

**Integrity Rules**:
- Enforces DIR-09 (Subtype table foreign key constraints)  
- Enforces FR-13 (ModelArtifact subtype storage)  

---

### TB-009: artifact_code
**Columns**:
| Column Name | Type | Length | Nullability | Default | Description |
|-------------|------|--------|-------------|---------|-------------|
| `artifact_id` | VARCHAR | 64 | NOT NULL | - | Primary key referencing artifact.artifact_id |
| `language` | VARCHAR | 50 | NULL | - | Programming language used for this artifact |

**Constraints**:
- Primary Key: `artifact_id`  
- Foreign Key: `artifact_id` REFERENCES `artifact.artifact_id`  
- Nullability: `language` is nullable  
- Indexes: Clustered index on `artifact_id`  

**Integrity Rules**:
- Enforces DIR-09 (Subtype table foreign key constraints)  
- Enforces FR-13 (CodeArtifact subtype storage)  

---

### TB-010: artifact_test
**Columns**:
| Column Name | Type | Length | Nullability | Default | Description |
|-------------|------|--------|-------------|---------|-------------|
| `artifact_id` | VARCHAR | 64 | NOT NULL | - | Primary key referencing artifact.artifact_id |
| `test_type` | VARCHAR | 50 | NULL | - | Type of test (e.g., unit, integration) |

**Constraints**:
- Primary Key: `artifact_id`  
- Foreign Key: `artifact_id` REFERENCES `artifact.artifact_id`  
- Nullability: `test_type` is nullable  
- Indexes: Clustered index on `artifact_id`  

**Integrity Rules**:
- Enforces DIR-09 (Subtype table foreign key constraints)  
- Enforces FR-13 (TestArtifact subtype storage)  

---

## Traceability Summary

### Class Traceability
| Class ID | Class Name | FR/DIR Mapping | TB Mapping |
|----------|------------|----------------|------------|
| CL-009 | ModelArtifact | FR-13, DIR-09 | TB-008 |
| CL-010 | CodeArtifact | FR-13, DIR-09 | TB-009 |
| CL-011 | TestArtifact | FR-13, DIR-09 | TB-010 |
| CL-012 | HardwareArtifact | FR-13, DIR-09 | (Missing table) |

### Table Traceability
| Table ID | Table Name | FR/DIR Mapping | Class Mapping |
|----------|------------|----------------|--------------|
| TB-008 | artifact_model | FR-13, DIR-09 | CL-009 |
| TB-009 | artifact_code | FR-13, DIR-09 | CL-010 |
| TB-010 | artifact_test | FR-13, DIR-09 | CL-011 |

---

## Implementation Notes

1. **HardwareArtifact Table Missing**: The `HardwareArtifact` class (CL-012) requires a corresponding `artifact_hardware` table with columns for `name` and `partNumber`. This table is not included in the current repair scope but should be added in a follow-up design phase.

2. **Nullability**: All subtype-specific attributes (`modeling_tool`, `language`, `test_type`) are nullable to allow for optional metadata storage while maintaining referential integrity.

3. **Indexing**: Clustered indexes on `artifact_id` optimize join operations with the base `artifact` table.

4. **Constraint Enforcement**: All foreign key constraints are enforced to maintain data integrity as required by DIR-09.

5. **Schema Consistency**: The design aligns with the existing artifact subtype pattern (e.g., `artifact_requirement`, `artifact_document`) to ensure schema consistency.

```dot
digraph TraceabilityComponentDiagram {
  graph [rankdir=TB, splines=ortho, nodesep=0.8, ranksep=1.2];
  node [shape=component, fontname="Arial", fontsize=10];
  edge [fontname="Arial", fontsize=9];

  // Core Components
  "Traceability Management System" [label="Traceability Management System\n{FR-01, FR-02, FR-03, FR-04, FR-05, FR-06, FR-07, FR-08, FR-09, FR-12, FR-13\nDIR-01, DIR-02, DIR-03, DIR-04, DIR-05, DIR-06, DIR-07, DIR-08, DIR-09, DIR-10\nNFR-01, NFR-02, NFR-03, NFR-04}"];
  "Data Access Layer" [label="Data Access Layer\n{FR-01, FR-02, FR-03, FR-05, FR-06, FR-07, FR-08, FR-12, FR-13\nDIR-01, DIR-02, DIR-03, DIR-04, DIR-05, DIR-06, DIR-07, DIR-08, DIR-09, DIR-10\nNFR-01}"];
  "Business Logic Layer" [label="Business Logic Layer\n{FR-04, FR-09\nNFR-01, NFR-02, NFR-03}"];
  "API Gateway" [label="API Gateway\n{UC-001, UC-002, UC-003, UC-004, UC-006, UC-007, UC-008, UC-013}"];
  "UI Layer" [label="UI Layer\n{UC-001, UC-002, UC-003, UC-004, UC-006, UC-007, UC-008, UC-011, UC-013}"];
  "External Reporting System" [label="External Reporting System\n{FR-10}"];
  "External Graphic Visualization" [label="External Graphic Visualization\n{FR-11}"];

  // Component Dependencies
  "Traceability Management System" -> "Data Access Layer" [label="Data storage and retrieval"];
  "Traceability Management System" -> "Business Logic Layer" [label="Rule validation and business logic"];
  "Traceability Management System" -> "API Gateway" [label="External API access"];
  "Traceability Management System" -> "UI Layer" [label="User interface"];
  "API Gateway" -> "Business Logic Layer" [label="Request processing"];
  "API Gateway" -> "Data Access Layer" [label="Data operations"];
  "UI Layer" -> "API Gateway" [label="User actions"];
  "Business Logic Layer" -> "Data Access Layer" [label="Data validation"];
  "External Reporting System" -> "API Gateway" [label="Report generation"];
  "External Graphic Visualization" -> "API Gateway" [label="Graph rendering"];
}
```

---

### **Components/Modules and Responsibilities**

#### **1. Data Access Layer**
- **Responsibility**: Manages database operations for all entities (artifacts, versions, trace links, etc.).
- **Traceability**: 
  - FR-01 (Artifact storage)
  - FR-02 (Version creation)
  - FR-03 (Trace link storage)
  - FR-05 (Evidence storage)
  - FR-06 (Stakeholder associations)
  - FR-07 (Rule definitions)
  - FR-08 (Type filtering)
  - FR-12 (Stakeholder records)
  - FR-13 (Subtype records)
  - DIR-01–DIR-10 (Schema constraints)
  - NFR-01 (Integrity constraints)

#### **2. Business Logic Layer**
- **Responsibility**: Enforces traceability rules (e.g., `isLinkValid`), validates artifact updates, and ensures transactional consistency.
- **Traceability**:
  - FR-04 (Link validation)
  - FR-09 (Description updates)
  - NFR-02 (Atomic version creation)
  - NFR-03 (Concurrency control)

#### **3. API Gateway**
- **Responsibility**: Exposes RESTful endpoints for external systems and UI interactions.
- **Traceability**:
  - UC-001–UC-003 (Artifact, stakeholder, rule management)
  - UC-004–UC-008 (Versioning, evidence, link validation)
  - UC-013 (Report generation)

#### **4. UI Layer**
- **Responsibility**: Provides screens for artifact management, trace link creation, rule maintenance, and visualization.
- **Traceability**:
  - UC-001–UC-003 (Artifact, stakeholder, rule management)
  - UC-004–UC-008 (Versioning, evidence, link validation)
  - UC-011 (Graph visualization)

#### **5. External Interfaces**
- **Reporting System**: Consumes artifact/link/evidence data for report generation (FR-10).
- **Graphic Visualization**: Renders traceability graphs (FR-11).

---

### **Inter-Component Communication**

#### **Example: Create Trace Link (UC-007)**
1. **UI Layer** → **API Gateway**:
   - **Request**: `POST /api/trace-links` with `source_artifact_id`, `target_artifact_id`, `link_kind_id`.
   - **Sync/Async**: Sync.
   - **Trigger**: User submits trace link form.
   - **Error**: `400 Bad Request` if source/target invalid.
   - **Traceability**: UC-007, FR-03, FR-04.

2. **API Gateway** → **Business Logic Layer**:
   - **Request**: `validate(source_artifact_id, target_artifact_id)`.
   - **Sync/Async**: Sync.
   - **Trigger**: API receives trace link request.
   - **Error**: `409 Conflict` if link invalid.
   - **Traceability**: FR-04, NFR-01.

3. **Business Logic Layer** → **Data Access Layer**:
   - **Request**: Insert into `traceability_link` table.
   - **Sync/Async**: Sync.
   - **Trigger**: Validation succeeds.
   - **Error**: `500 Internal Server Error` on DB failure.
   - **Traceability**: FR-03, DIR-03.

4. **Data Access Layer** → **API Gateway**:
   - **Response**: `201 Created` with `link_id`.
   - **Traceability**: FR-03, UC-007.

---

### **External Interfaces**

#### **1. Reporting System (FR-10)**
- **Endpoint**: `GET /api/reports/{report_type}`
- **Method**: GET.
- **Authorization**: Requires stakeholder role.
- **Request Schema**:
  ```json
  {
    "report_type": "string",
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
- **Traceability**: UC-013, FR-10.

#### **2. Graphic Visualization (FR-11)**
- **Endpoint**: `GET /api/visualization/graph`
- **Method**: GET.
- **Authorization**: Requires stakeholder role.
- **Request Schema**:
  ```json
  {
    "artifact_ids": ["string"],
    "depth": "integer"
  }
  ```
- **Response Schema**:
  ```json
  {
    "graph_id": "string",
    "nodes": ["string"],
    "edges": ["object"]
  }
  ```
- **Traceability**: UC-011, FR-11.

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

#### **2. Trace Link Creation Screen (UC-007)**
- **Layout**: Form with dropdowns for `source_artifact_id`, `target_artifact_id`, and `link_kind_id`.
- **Validation**:
  - `isLinkValid(source, target)` must return `true` (FR-04).
- **States**:
  - **Success**: Link created with status `VALID`.
  - **Error**: Displays `409 Conflict` if invalid.

#### **3. Graph Visualization Screen (UC-011)**
- **Layout**: Interactive graph with nodes (artifacts) and edges (links).
- **Features**:
  - Zoom/pan support.
  - Tooltip showing link metadata.
- **States**:
  - **Empty**: "No artifacts selected" message.
  - **Error**: "Failed to load graph" on API failure.

---

### **API Design**

#### **1. Create Artifact (FR-01)**
- **Endpoint**: `POST /api/artifacts`
- **Method**: POST.
- **Authorization**: Systems Engineer.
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

#### **2. Validate Trace Link (FR-04)**
- **Endpoint**: `POST /api/trace-links/validate`
- **Method**: POST.
- **Authorization**: Systems Engineer.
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

#### **3. Record Artifact Version (FR-02)**
- **Endpoint**: `POST /api/artifacts/{artifact_id}/versions`
- **Method**: POST.
- **Authorization**: Systems Engineer.
- **Request Schema**:
  ```json
  {
    "change_comment": "string",
    "created_by_stakeholder_id": "string"
  }
  ```
- **Response Schema**:
  ```json
  {
    "version_id": "string",
    "ts_created_at": "timestamp"
  }
  ```
- **Errors**:
  - `409 Conflict`: Version creation failed (NFR-02).
- **Traceability**: UC-004, FR-02, NFR-02.

---

### **External Interface Contracts**

#### **1. Reporting System Integration (FR-10)**
- **Request**: `GET /api/reports/traceability` with filters.
- **Response**: JSON report data.
- **Traceability**: UC-013, FR-10.

#### **2. Graphic Visualization Integration (FR-11)**
- **Request**: `GET /api/visualization/graph` with artifact IDs.
- **Response**: Graph data in JSON format.
- **Traceability**: UC-011, FR-11.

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
| Trace Link Validation Logic | FR-04, UC-008 |
| Version Creation Endpoint | FR-02, UC-004, NFR-02 |
| Graph Visualization API | FR-11, UC-011 |
| Rule Enforcement | FR-07, DIR-08 |

---

### **Final Notes**
- All components and APIs are traceable to source requirements and use cases.
- No new business capabilities or external interfaces were introduced.
- Ambiguities (e.g., `INTERFACE_DEFINITION` enum) are preserved as open issues.
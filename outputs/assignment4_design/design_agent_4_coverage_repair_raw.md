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
-- Generated from the Requirements Agent package; source tables are not manually re-entered.



CREATE TABLE artifact_type (
  artifact_type_id INT PRIMARY KEY, AUTO_INCREMENT,
  type_name VARCHAR(50) NOT NULL, UNIQUE
);

CREATE TABLE trace_link_kind (
  link_kind_id INT PRIMARY KEY, AUTO_INCREMENT,
  kind_name VARCHAR(30) NOT NULL, UNIQUE
);

CREATE TABLE trace_status (
  trace_status_id INT PRIMARY KEY, AUTO_INCREMENT,
  status_name VARCHAR(20) NOT NULL, UNIQUE
);

CREATE TABLE stakeholder (
  stakeholder_id VARCHAR(64) PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  title VARCHAR(100) NULLABLE,
  role VARCHAR(80) NULLABLE,
  affiliation VARCHAR(120) NULLABLE,
  contact_id VARCHAR(100) UNIQUE, NULLABLE
);

CREATE TABLE structured_timestamp (
  ts_id INT PRIMARY KEY, AUTO_INCREMENT,
  Year INT NOT NULL,
  Month INT NOT NULL,
  Day INT NOT NULL,
  Hour INT NOT NULL,
  Minute INT NOT NULL
);

CREATE TABLE artifact (
  artifact_id VARCHAR(64) PRIMARY KEY,
  Name VARCHAR(120) NOT NULL,
  location_uri VARCHAR(255) NOT NULL,
  description TEXT NULLABLE,
  artifact_type_id INT FOREIGN KEY REFERENCES artifact_type(artifact_type_id), NOT NULL
);

CREATE TABLE artifact_requirement (
  artifact_id VARCHAR(64) PRIMARY KEY, FOREIGN KEY REFERENCES artifact(artifact_id),
  priority VARCHAR(20) NULLABLE
);

CREATE TABLE artifact_model (
  artifact_id VARCHAR(64) PRIMARY KEY, FOREIGN KEY REFERENCES artifact(artifact_id),
  modeling_tool VARCHAR(80) NULLABLE
);

CREATE TABLE artifact_code (
  artifact_id VARCHAR(64) PRIMARY KEY, FOREIGN KEY REFERENCES artifact(artifact_id),
  language VARCHAR(50) NULLABLE
);

CREATE TABLE artifact_test (
  artifact_id VARCHAR(64) PRIMARY KEY, FOREIGN KEY REFERENCES artifact(artifact_id),
  test_type VARCHAR(50) NULLABLE
);

CREATE TABLE artifact_hardware (
  artifact_id VARCHAR(64) PRIMARY KEY, FOREIGN KEY REFERENCES artifact(artifact_id),
  name VARCHAR(120) NOT NULL,
  part_number VARCHAR(80) NULLABLE
);

CREATE TABLE artifact_document (
  artifact_id VARCHAR(64) PRIMARY KEY, FOREIGN KEY REFERENCES artifact(artifact_id),
  file_format VARCHAR(30) NULLABLE
);

CREATE TABLE artifact_version (
  version_id VARCHAR(64) PRIMARY KEY,
  artifact_id VARCHAR(64) FOREIGN KEY REFERENCES artifact(artifact_id), NOT NULL,
  change_comment TEXT NULLABLE,
  ts_created_at INT FOREIGN KEY REFERENCES structured_timestamp(ts_id), NOT NULL,
  created_by_stakeholder_id VARCHAR(64) FOREIGN KEY REFERENCES stakeholder(stakeholder_id), NOT NULL
);

CREATE TABLE traceability_link (
  link_id VARCHAR(64) PRIMARY KEY,
  source_artifact_id VARCHAR(64) FOREIGN KEY REFERENCES artifact(artifact_id), NOT NULL,
  target_artifact_id VARCHAR(64) FOREIGN KEY REFERENCES artifact(artifact_id), NOT NULL,
  link_kind_id INT FOREIGN KEY REFERENCES trace_link_kind(link_kind_id), NOT NULL,
  trace_status_id INT FOREIGN KEY REFERENCES trace_status(trace_status_id), NOT NULL
);

CREATE TABLE trace_evidence (
  evidence_id VARCHAR(64) PRIMARY KEY,
  trace_link_id VARCHAR(64) FOREIGN KEY REFERENCES traceability_link(link_id), NOT NULL,
  rationale TEXT NULLABLE,
  notes TEXT NULLABLE,
  ts_recorded_at INT FOREIGN KEY REFERENCES structured_timestamp(ts_id), NOT NULL,
  created_by_stakeholder_id VARCHAR(64) FOREIGN KEY REFERENCES stakeholder(stakeholder_id), NOT NULL
);

CREATE TABLE traceability_rule (
  rule_id VARCHAR(64) PRIMARY KEY,
  rule_description TEXT NULLABLE
);

CREATE TABLE rule_allowed_link_kind_junction (
  rule_id VARCHAR(64) FOREIGN KEY REFERENCES traceability_rule(rule_id), COMPOSITE PRIMARY KEY,
  link_kind_id INT FOREIGN KEY REFERENCES trace_link_kind(link_kind_id), COMPOSITE PRIMARY KEY
);

CREATE TABLE trace_rule_artifacttype_junction (
  rule_id VARCHAR(64) FOREIGN KEY REFERENCES traceability_rule(rule_id), COMPOSITE PRIMARY KEY,
  artifact_type_id INT FOREIGN KEY REFERENCES artifact_type(artifact_type_id), COMPOSITE PRIMARY KEY
);

CREATE TABLE req_stakeholder_junction (
  req_artifact_id VARCHAR(64) FOREIGN KEY REFERENCES artifact_requirement(artifact_id), COMPOSITE PRIMARY KEY,
  stakeholder_id VARCHAR(64) FOREIGN KEY REFERENCES stakeholder(stakeholder_id), COMPOSITE PRIMARY KEY
);

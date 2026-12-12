# Requirements Human Review Worksheet

The AI-generated text below is copied from the raw Requirements Agent output. The three personal-review columns are intentionally blank for the student's individual comments.

| Requirement ID | AI-Generated Requirement | My Comment | Justification | Suggested Alternative |
|---|---|---|---|---|
| FR-01 | The system shall store artifact metadata including ID, name, URI, description, and artifact type. |  |  |  |
| FR-02 | The system shall record artifact versions with change comments, timestamps, and creator stakeholder IDs. |  |  |  |
| FR-03 | The system shall store trace links with source/target artifact IDs, link kind, and status. |  |  |  |
| FR-04 | The system shall validate trace links using `TraceabilityRule.isLinkValid()` based on permitted link kinds and artifact types. |  |  |  |
| FR-05 | The system shall record trace evidence with rationale, notes, timestamps, and creator stakeholder IDs. |  |  |  |
| FR-06 | The system shall associate stakeholders with requirement artifacts. |  |  |  |
| FR-07 | The system shall enforce traceability rules by defining permitted link kinds and artifact types. |  |  |  |
| FR-08 | The system shall retrieve artifacts filtered by artifact type. |  |  |  |
| FR-09 | The system shall allow updating artifact descriptions. |  |  |  |
| FR-10 | The system shall generate traceability reports using trace link, artifact, and evidence data. |  |  |  |
| DIR-01 | Each artifact shall have a unique `artifact_id`. |  |  |  |
| DIR-02 | Each stakeholder shall have a unique `stakeholder_id`. |  |  |  |
| DIR-03 | Each trace link shall have a unique `link_id`. |  |  |  |
| DIR-04 | Artifact types shall be unique and non-null. |  |  |  |
| DIR-05 | Trace link kinds shall be unique and non-null. |  |  |  |
| DIR-06 | Artifact versions must reference valid artifacts and stakeholders. |  |  |  |
| DIR-07 | Trace evidence must reference valid trace links and stakeholders. |  |  |  |
| DIR-08 | Traceability rules must reference valid artifact types and link kinds. |  |  |  |
| NFR-01 | The system shall maintain referential integrity for all database relationships. |  |  |  |
| NFR-02 | The system shall ensure atomicity for artifact version creation operations. |  |  |  |
| NFR-03 | The system shall support concurrent stakeholder interactions without data corruption. |  |  |  |
| NFR-04 | The system shall preserve audit trails for all artifact and trace link modifications. |  |  |  |

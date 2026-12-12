# ChatGPT Review

Reviewed inputs/instructor_source.md sections 4-6, outputs/02_requirements_optimized.md sections 5-10 and 12, and the Requirements Agent package. The review is a checkpoint alongside the two-agent hand-off; it does not edit the Modelling Agent input.

Result: 27 unique IDs (13 FR, 10 DIR, 4 NFR); 27 matrix IDs; 23 ACTIVE and 4 marked REQUIRES STAKEHOLDER VALIDATION. The formal and matrix statuses match for every ID.

| Review area | Evidence | Result |
|---|---|---|
| Coverage | Sections 5-7 contain 27 formal rows: 13 FR, 10 DIR, 4 NFR; duplicate IDs: 0. | PASS |
| Traceability matrix | Section 10 has 27 IDs; missing: none; extra: none; status mismatches: none. | PASS |
| Source and package alignment | Inspected instructor UML and schema against FR-02, FR-04, FR-13 and DIR-09; 13 classes, 3 enums, 11 associations, 19 tables; 10 proposed operations, invalid mappings: 0. | PASS |
| Testability | 23 are marked ACTIVE; 4 require stakeholder validation: FR-10, FR-11, NFR-02, NFR-03. FR-04 is ACTIVE but its rule algorithm is not specified. | SPECIFICATION GAP |
| Open model issues | Five concrete issues are listed below with the conflicting source facts and required decision. | DESIGN DECISIONS OPEN |

## Requirements needing stakeholder validation

| ID | What the review found | Decision needed |
|---|---|---|
| FR-10 | The requirement names report fields, but no report format, filtering, or expected example is specified. | Confirm report format, required filters, and an example output for acceptance testing. |
| FR-11 | The requirement names artifact and link information, but no interaction or layout behavior is specified. | Confirm visible fields, navigation or filtering actions, and an example graph for acceptance testing. |
| NFR-02 | Atomicity is requested, but the transaction boundary and rollback outcome are undefined. | Define which records commit together and the expected state after each failure case. |
| NFR-03 | The consistency goal has no concurrent-user count, workload, or pass threshold. | Set the concurrent workload and a measurable lost-update and constraint-integrity criterion. |

## Model and specification decisions

| Issue | What the review found | Decision needed |
|---|---|---|
| FR-04 validation rule | The UML names isLinkValid and the rule junctions, but does not define the complete decision algorithm or invalid-link behavior. | Specify allowed source/target type combinations and the response for an invalid link. |
| Artifact link multiplicity | The source UML gives many-to-many ends; traceability_link has one source_artifact_id and one target_artifact_id per row. | Confirm the intended cardinality represented by each link record. |
| HardwareArtifact.name | HardwareArtifact declares name while inheriting Artifact.name. | Decide whether the child field is distinct, an override, or a duplicate to remove. |
| INTERFACE_DEFINITION | ArtifactType includes INTERFACE_DEFINITION; the supplied class and table lists have no matching subtype. | Confirm whether it uses only the base artifact or needs a subtype. |
| Timestamp meaning | StructuredTimestamp has minute precision and no timezone or seconds field. | Define timezone and precision before comparing or ordering events. |

## Recommendation

Continue modelling with the 23 active requirements. Before baselining the specification, resolve the four validation requirements and FR-04's rule behavior; settle the listed model decisions before database and API implementation.

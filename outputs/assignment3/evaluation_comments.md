# Assignment 3 Concrete Evaluation Comments

## Workflow result

The Requirements Agent extracted 27 requirement IDs, 13 candidate UML classes, and 19 database tables. It sent one hashed package through `InterAgentChannel`; the Modelling Agent received the package by message and generated all three diagram outputs. The communication log records `manual_model_input=False` for both send and receive events.

## ChatGPT review

The independent ChatGPT review checked the requirements package before modelling. It found 27 requirement IDs, 27 IDs in the traceability matrix, 23 active requirements, and 4 requirements that still need stakeholder validation. The review passed ID and matrix coverage checks and recommends proceeding with the active requirements while obtaining acceptance criteria for the validation items. The full review is stored in `outputs/assignment3/chatgpt_review.md` and `.json`; it is a review checkpoint rather than a third agent or a manual modelling input.

## Observed and corrected diagram issues

- The expanded native Papyrus use-case notation retains Systems Engineer as the source actor and marks five other roles as design proposals. It contains 13 use cases, 16 actor associations and five UML include arrows. Requirements Engineer and Tester come from Stakeholder.role examples; Developer, Project Manager and Quality Auditor are additional proposed participants. All proposed role assignments and the include decomposition need stakeholder confirmation.
- The native class model contains six Artifact specializations and all 11 associations transcribed from the instructor UML source, with separate source and target ends, role names, and multiplicities. The crossing association edge views are retained but hidden in the readable class/type overview; the Word report lists every relationship and endpoint multiplicity. The source's explicit `HardwareArtifact.name` attribute is retained and flagged because it duplicates inherited `Artifact.name`.
- The separate ERD includes all 19 entities. Several foreign-key lines still converge around `artifact`, `traceability_link`, `artifact_version`, and `trace_evidence`; its SQL DDL and PK/FK labels provide a direct check when that area is dense.

## Supplemental UML operations

The instructor source explicitly defines `TraceabilityRule.isLinkValid(source: Artifact, target: Artifact): Boolean`. The class diagram adds 10 methods as design proposals derived from FR/DIR requirements; they are marked supplemental in the requirements and package and are not attributed to the instructor:

- `StructuredTimestamp.isValid(): Boolean`
- `Stakeholder.assignToRequirement(requirement: RequirementArtifact): Boolean`
- `Artifact.updateDescription(newDescription: String): Boolean`
- `Artifact.addVersion(version: Version): Boolean`
- `Version.recordChange(changeComment: String, createdAt: StructuredTimestamp, createdBy: Stakeholder): Boolean`
- `TraceabilityLink.validate(rule: TraceabilityRule): Boolean`
- `TraceabilityLink.updateStatus(newStatus: TraceStatus): void`
- `TraceEvidence.capture(link: TraceabilityLink, rationale: String, notes: String, recordedAt: StructuredTimestamp, createdBy: Stakeholder): Boolean`
- `TraceabilityRule.allowsLinkKind(kind: TraceLinkKind): Boolean`
- `TraceabilityRule.allowsArtifactType(type: ArtifactType): Boolean`

## Output acceptance criteria

- Requirements package: 27 unique requirement IDs; every ID appears in the traceability matrix; the four stakeholder-validation items remain explicit; each proposed operation maps to an FR or DIR.
- Use-case diagram: one source actor, five clearly marked proposed roles, one TMS boundary, 13 use cases, 16 separately selectable actor associations and five include relationships; the Papyrus notation references the semantic UML model.
- Class diagram: 13 source classes, three enumerations, all 11 source associations and multiplicities, source attributes and inheritance, and 11 typed operations (one instructor-defined method plus ten proposals). Papyrus semantic links must resolve to the `.uml` model.
- ERD: 19 `CREATE TABLE` statements with the instructor column names, data types, and key/null/unique constraints retained; the independent bridge must return success.
- Workflow evidence: the channel send and receive records must share one message ID and SHA-256 payload hash, and both must report `manual_model_input=False`. The Word report and PNG flow distinguish Papyrus-exported figures from separate PlantUML previews and editable Papyrus resources.

## Requirement-to-model mismatches

- FR-10 and FR-11 require reporting and graphical visualization, but the source does not define report formats, interaction behavior, or acceptance criteria. The generated models represent these as use cases and outputs, not as invented database tables.
- NFR-02 and NFR-03 are derived transaction/concurrency requirements. They are documented in the requirements package, but no UML class or schema table proves a transaction boundary or concurrency target.
- The source contains the `INTERFACE_DEFINITION` artifact type without a corresponding artifact subtype table. The class and ERD outputs retain the catalog value and make the missing subtype visible.
- The UML source shows source/target Artifact-to-TraceabilityLink ends as many-to-many, while `traceability_link` has one source and one target foreign key per row. The class model preserves the source UML multiplicities and the ERD preserves the table definition; stakeholder confirmation is needed before implementation.

## Agent-to-tool communication

- The agent hand-off is fully automated and hashable. The run used `Papyrus bridge status: external_tool/external_tool` and `ERD bridge status: external_tool`. Bridge commands and native diagram generation are recorded in `tools/run_assignment3_configured.ps1` and `tools/generate_papyrus_native.py`.
- The Papyrus-compatible bridge validates the UML2 files and produces separate PlantUML preview PNGs. The native generator creates editable `.notation` and `.di` views against the semantic UML models. Eclipse Papyrus Desktop's `ExportAllDiagramsEngine` then exports the actual Papyrus use-case and class diagram PNGs. The independent ERD bridge checks the generated SQL table count and renders its ERD.
- Tool adapters receive the package only after the channel receive event. This keeps the required data flow auditable; tool-specific mappings are maintained in the adapter and native model generator.

## Practical Papyrus and ERD challenges

- Eclipse Papyrus Desktop 2025-06 (7.1.0) is installed and configured with isolated workspaces. The native model package contains `.uml`, `.notation`, and `.di` resources for both UML diagrams. Papyrus Desktop's own export engine creates the PNG figures in the report; separate PlantUML preview images remain available for quick review.
- A practical integration challenge was that validating UML/XMI and generating PlantUML previews alone did not produce a Papyrus workbench image. The workflow now opens the Papyrus-native `.di` resources in the Papyrus export engine, verifies one stable PNG per model, and records the export manifest.
- ERD tools differ in how they infer composite keys and foreign keys from DDL. The generated SQL preserves the source constraints, while the preview labels PK/FK columns so a reviewer can compare the diagram to the instructor schema.

## Recommendation

The multi-agent workflow produces two editable Papyrus diagrams, a separate ERD, a detailed input-agent-output flow, communication evidence, and the independent ChatGPT review. The acceptance criteria above make each output checkable; stakeholder decisions and the traceability ERD's dense connector area remain the recorded review items.

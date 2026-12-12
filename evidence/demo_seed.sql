-- TraceLab recording data, exported from labeled demonstration records.
-- The stakeholder contact value is a public placeholder.
-- Run after schema.sql on an empty database, before starting TraceLab.
SET XACT_ABORT ON;
BEGIN TRANSACTION;
IF EXISTS (SELECT 1 FROM dbo.[artifact_type])
    THROW 50001, 'Load the demo only into empty TraceLab tables.', 1;
IF EXISTS (SELECT 1 FROM dbo.[trace_link_kind])
    THROW 50001, 'Load the demo only into empty TraceLab tables.', 1;
IF EXISTS (SELECT 1 FROM dbo.[trace_status])
    THROW 50001, 'Load the demo only into empty TraceLab tables.', 1;
IF EXISTS (SELECT 1 FROM dbo.[stakeholder])
    THROW 50001, 'Load the demo only into empty TraceLab tables.', 1;
IF EXISTS (SELECT 1 FROM dbo.[structured_timestamp])
    THROW 50001, 'Load the demo only into empty TraceLab tables.', 1;
IF EXISTS (SELECT 1 FROM dbo.[artifact])
    THROW 50001, 'Load the demo only into empty TraceLab tables.', 1;
IF EXISTS (SELECT 1 FROM dbo.[artifact_requirement])
    THROW 50001, 'Load the demo only into empty TraceLab tables.', 1;
IF EXISTS (SELECT 1 FROM dbo.[artifact_model])
    THROW 50001, 'Load the demo only into empty TraceLab tables.', 1;
IF EXISTS (SELECT 1 FROM dbo.[artifact_code])
    THROW 50001, 'Load the demo only into empty TraceLab tables.', 1;
IF EXISTS (SELECT 1 FROM dbo.[artifact_test])
    THROW 50001, 'Load the demo only into empty TraceLab tables.', 1;
IF EXISTS (SELECT 1 FROM dbo.[artifact_hardware])
    THROW 50001, 'Load the demo only into empty TraceLab tables.', 1;
IF EXISTS (SELECT 1 FROM dbo.[artifact_document])
    THROW 50001, 'Load the demo only into empty TraceLab tables.', 1;
IF EXISTS (SELECT 1 FROM dbo.[artifact_version])
    THROW 50001, 'Load the demo only into empty TraceLab tables.', 1;
IF EXISTS (SELECT 1 FROM dbo.[traceability_link])
    THROW 50001, 'Load the demo only into empty TraceLab tables.', 1;
IF EXISTS (SELECT 1 FROM dbo.[trace_evidence])
    THROW 50001, 'Load the demo only into empty TraceLab tables.', 1;
IF EXISTS (SELECT 1 FROM dbo.[traceability_rule])
    THROW 50001, 'Load the demo only into empty TraceLab tables.', 1;
IF EXISTS (SELECT 1 FROM dbo.[rule_allowed_link_kind_junction])
    THROW 50001, 'Load the demo only into empty TraceLab tables.', 1;
IF EXISTS (SELECT 1 FROM dbo.[trace_rule_artifacttype_junction])
    THROW 50001, 'Load the demo only into empty TraceLab tables.', 1;
IF EXISTS (SELECT 1 FROM dbo.[req_stakeholder_junction])
    THROW 50001, 'Load the demo only into empty TraceLab tables.', 1;
SET IDENTITY_INSERT dbo.[artifact_type] ON;
INSERT INTO dbo.[artifact_type] ([artifact_type_id], [type_name]) VALUES (50, N'ARCHITECTURE_MODEL');
INSERT INTO dbo.[artifact_type] ([artifact_type_id], [type_name]) VALUES (55, N'DOCUMENT');
INSERT INTO dbo.[artifact_type] ([artifact_type_id], [type_name]) VALUES (53, N'HARDWARE_SPEC');
INSERT INTO dbo.[artifact_type] ([artifact_type_id], [type_name]) VALUES (56, N'INTERFACE_DEFINITION');
INSERT INTO dbo.[artifact_type] ([artifact_type_id], [type_name]) VALUES (49, N'REQUIREMENT_SPEC');
INSERT INTO dbo.[artifact_type] ([artifact_type_id], [type_name]) VALUES (54, N'SIMULATION_OUTPUT');
INSERT INTO dbo.[artifact_type] ([artifact_type_id], [type_name]) VALUES (51, N'SOURCE_CODE');
INSERT INTO dbo.[artifact_type] ([artifact_type_id], [type_name]) VALUES (52, N'TEST_CASE');
SET IDENTITY_INSERT dbo.[artifact_type] OFF;
SET IDENTITY_INSERT dbo.[trace_link_kind] ON;
INSERT INTO dbo.[trace_link_kind] ([link_kind_id], [kind_name]) VALUES (48, N'CONFLICTS_WITH');
INSERT INTO dbo.[trace_link_kind] ([link_kind_id], [kind_name]) VALUES (49, N'DEPENDS_ON');
INSERT INTO dbo.[trace_link_kind] ([link_kind_id], [kind_name]) VALUES (46, N'DERIVES_FROM');
INSERT INTO dbo.[trace_link_kind] ([link_kind_id], [kind_name]) VALUES (44, N'IMPLEMENTS');
INSERT INTO dbo.[trace_link_kind] ([link_kind_id], [kind_name]) VALUES (47, N'REFINES');
INSERT INTO dbo.[trace_link_kind] ([link_kind_id], [kind_name]) VALUES (43, N'SATISFIES');
INSERT INTO dbo.[trace_link_kind] ([link_kind_id], [kind_name]) VALUES (45, N'VERIFIES');
SET IDENTITY_INSERT dbo.[trace_link_kind] OFF;
SET IDENTITY_INSERT dbo.[trace_status] ON;
INSERT INTO dbo.[trace_status] ([trace_status_id], [status_name]) VALUES (27, N'BROKEN');
INSERT INTO dbo.[trace_status] ([trace_status_id], [status_name]) VALUES (28, N'OBSOLETE');
INSERT INTO dbo.[trace_status] ([trace_status_id], [status_name]) VALUES (25, N'PROPOSED');
INSERT INTO dbo.[trace_status] ([trace_status_id], [status_name]) VALUES (26, N'VALID');
SET IDENTITY_INSERT dbo.[trace_status] OFF;
INSERT INTO dbo.[stakeholder] ([stakeholder_id], [name], [title], [role], [affiliation], [contact_id]) VALUES (N'UI-DEMO-ENG', N'Demo Systems Engineer', NULL, N'Systems Engineer', N'Capstone demonstration', N'demo-engineer@example.invalid');
SET IDENTITY_INSERT dbo.[structured_timestamp] ON;
INSERT INTO dbo.[structured_timestamp] ([ts_id], [year], [month], [day], [hour], [minute]) VALUES (7, 2026, 11, 4, 13, 29);
INSERT INTO dbo.[structured_timestamp] ([ts_id], [year], [month], [day], [hour], [minute]) VALUES (8, 2026, 11, 4, 13, 30);
SET IDENTITY_INSERT dbo.[structured_timestamp] OFF;
INSERT INTO dbo.[artifact] ([artifact_id], [name], [location_uri], [description], [artifact_type_id]) VALUES (N'UI-DEMO-CODE', N'Traceability implementation', N'urn:ui-demo:source-code', N'Demonstration code artifact aligned to the class model.', 51);
INSERT INTO dbo.[artifact] ([artifact_id], [name], [location_uri], [description], [artifact_type_id]) VALUES (N'UI-DEMO-DOC', N'Engineering review report', N'urn:ui-demo:doc', N'Demonstration record for runnable UI acceptance; not a historical agent output.', 55);
INSERT INTO dbo.[artifact] ([artifact_id], [name], [location_uri], [description], [artifact_type_id]) VALUES (N'UI-DEMO-HW', N'Workstation hardware specification', N'urn:ui-demo:hw', N'Demonstration record for runnable UI acceptance; not a historical agent output.', 53);
INSERT INTO dbo.[artifact] ([artifact_id], [name], [location_uri], [description], [artifact_type_id]) VALUES (N'UI-DEMO-MODEL', N'Traceability architecture', N'urn:ui-demo:model', N'Demonstration record for runnable UI acceptance; not a historical agent output.', 50);
INSERT INTO dbo.[artifact] ([artifact_id], [name], [location_uri], [description], [artifact_type_id]) VALUES (N'UI-DEMO-REQ', N'Safety requirement', N'urn:ui-demo:requirement', N'Demonstration record: maintain end-to-end traceability.', 49);
INSERT INTO dbo.[artifact] ([artifact_id], [name], [location_uri], [description], [artifact_type_id]) VALUES (N'UI-DEMO-TEST', N'Validation test specification', N'urn:ui-demo:test', N'Demonstration record for runnable UI acceptance; not a historical agent output.', 52);
INSERT INTO dbo.[artifact_requirement] ([artifact_id], [priority]) VALUES (N'UI-DEMO-REQ', N'HIGH');
INSERT INTO dbo.[artifact_model] ([artifact_id], [modeling_tool]) VALUES (N'UI-DEMO-MODEL', N'Eclipse Papyrus');
INSERT INTO dbo.[artifact_code] ([artifact_id], [language]) VALUES (N'UI-DEMO-CODE', N'Python');
INSERT INTO dbo.[artifact_test] ([artifact_id], [test_type]) VALUES (N'UI-DEMO-TEST', N'Integration');
INSERT INTO dbo.[artifact_hardware] ([artifact_id], [name], [part_number]) VALUES (N'UI-DEMO-HW', N'Workstation hardware specification', N'DEMO-WS-01');
INSERT INTO dbo.[artifact_document] ([artifact_id], [file_format]) VALUES (N'UI-DEMO-DOC', N'PDF');
INSERT INTO dbo.[artifact_version] ([version_id], [artifact_id], [change_comment], [ts_created_at], [created_by_stakeholder_id]) VALUES (N'UI-DEMO-V1', N'UI-DEMO-CODE', N'Demonstration: class-aligned browser workflow verified.', 7, N'UI-DEMO-ENG');
INSERT INTO dbo.[traceability_link] ([link_id], [source_artifact_id], [target_artifact_id], [link_kind_id], [trace_status_id]) VALUES (N'UI-DEMO-L1', N'UI-DEMO-CODE', N'UI-DEMO-REQ', 44, 26);
INSERT INTO dbo.[traceability_link] ([link_id], [source_artifact_id], [target_artifact_id], [link_kind_id], [trace_status_id]) VALUES (N'UI-DEMO-L2', N'UI-DEMO-MODEL', N'UI-DEMO-REQ', 47, 26);
INSERT INTO dbo.[traceability_link] ([link_id], [source_artifact_id], [target_artifact_id], [link_kind_id], [trace_status_id]) VALUES (N'UI-DEMO-L3', N'UI-DEMO-CODE', N'UI-DEMO-MODEL', 44, 26);
INSERT INTO dbo.[traceability_link] ([link_id], [source_artifact_id], [target_artifact_id], [link_kind_id], [trace_status_id]) VALUES (N'UI-DEMO-L4', N'UI-DEMO-TEST', N'UI-DEMO-CODE', 45, 26);
INSERT INTO dbo.[traceability_link] ([link_id], [source_artifact_id], [target_artifact_id], [link_kind_id], [trace_status_id]) VALUES (N'UI-DEMO-L5', N'UI-DEMO-TEST', N'UI-DEMO-REQ', 45, 26);
INSERT INTO dbo.[traceability_link] ([link_id], [source_artifact_id], [target_artifact_id], [link_kind_id], [trace_status_id]) VALUES (N'UI-DEMO-L6', N'UI-DEMO-HW', N'UI-DEMO-REQ', 43, 26);
INSERT INTO dbo.[traceability_link] ([link_id], [source_artifact_id], [target_artifact_id], [link_kind_id], [trace_status_id]) VALUES (N'UI-DEMO-L7', N'UI-DEMO-DOC', N'UI-DEMO-MODEL', 47, 26);
INSERT INTO dbo.[trace_evidence] ([evidence_id], [trace_link_id], [rationale], [notes], [ts_recorded_at], [created_by_stakeholder_id]) VALUES (N'UI-DEMO-E1', N'UI-DEMO-L1', N'Demonstration: implementation-to-requirement trace validated with the modeled rule.', N'Browser acceptance sample, not a historical LLM-generated result.', 8, N'UI-DEMO-ENG');
INSERT INTO dbo.[traceability_rule] ([rule_id], [rule_description]) VALUES (N'UI-DEMO-RULE', N'Demonstration: implementation and verification traceability.');
INSERT INTO dbo.[rule_allowed_link_kind_junction] ([rule_id], [link_kind_id]) VALUES (N'UI-DEMO-RULE', 43);
INSERT INTO dbo.[rule_allowed_link_kind_junction] ([rule_id], [link_kind_id]) VALUES (N'UI-DEMO-RULE', 44);
INSERT INTO dbo.[rule_allowed_link_kind_junction] ([rule_id], [link_kind_id]) VALUES (N'UI-DEMO-RULE', 45);
INSERT INTO dbo.[rule_allowed_link_kind_junction] ([rule_id], [link_kind_id]) VALUES (N'UI-DEMO-RULE', 47);
INSERT INTO dbo.[trace_rule_artifacttype_junction] ([rule_id], [artifact_type_id]) VALUES (N'UI-DEMO-RULE', 49);
INSERT INTO dbo.[trace_rule_artifacttype_junction] ([rule_id], [artifact_type_id]) VALUES (N'UI-DEMO-RULE', 50);
INSERT INTO dbo.[trace_rule_artifacttype_junction] ([rule_id], [artifact_type_id]) VALUES (N'UI-DEMO-RULE', 51);
INSERT INTO dbo.[trace_rule_artifacttype_junction] ([rule_id], [artifact_type_id]) VALUES (N'UI-DEMO-RULE', 52);
INSERT INTO dbo.[trace_rule_artifacttype_junction] ([rule_id], [artifact_type_id]) VALUES (N'UI-DEMO-RULE', 53);
INSERT INTO dbo.[trace_rule_artifacttype_junction] ([rule_id], [artifact_type_id]) VALUES (N'UI-DEMO-RULE', 55);
INSERT INTO dbo.[req_stakeholder_junction] ([req_artifact_id], [stakeholder_id]) VALUES (N'UI-DEMO-REQ', N'UI-DEMO-ENG');
COMMIT TRANSACTION;

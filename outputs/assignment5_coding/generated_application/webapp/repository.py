"""Browser persistence adapter: existing 19-table schema, no substitute database.

Every operation uses one transaction. Test callers may supply a rollback-only
transaction factory against SQL Server without modifying the production schema.
"""
from contextlib import contextmanager

from domain import Artifact, ArtifactType, TraceLinkKind, TraceStatus, TraceabilityLink, TraceabilityRule
from domain.errors import DomainValidationError
from executable_sqlserver_repository import SqlServerRepository, DatabaseOperationError
from sqlserver_database import transaction

TABLES = (
    'artifact_type', 'trace_link_kind', 'trace_status', 'stakeholder',
    'structured_timestamp', 'artifact', 'artifact_requirement', 'artifact_model',
    'artifact_code', 'artifact_test', 'artifact_hardware', 'artifact_document',
    'artifact_version', 'traceability_link', 'trace_evidence', 'traceability_rule',
    'rule_allowed_link_kind_junction', 'trace_rule_artifacttype_junction',
    'req_stakeholder_junction',
)
SUBTYPES = {
    'REQUIREMENT_SPEC': 'requirement', 'ARCHITECTURE_MODEL': 'model',
    'SOURCE_CODE': 'code', 'TEST_CASE': 'test', 'HARDWARE_SPEC': 'hardware',
    'DOCUMENT': 'document',
}


def rows(connection, sql, *params):
    cursor = connection.cursor()
    cursor.execute(sql, *params)
    names = [d[0] for d in cursor.description]
    return [dict(zip(names, r)) for r in cursor.fetchall()]


class ConsoleRepository(SqlServerRepository):
    def __init__(self, transaction_factory=None):
        self.transaction_factory = transaction_factory or transaction

    def execute(self, operation, payload):
        # Public callers select from the application operation registry, not SQL.
        handler = getattr(self, '_' + operation, None)
        if not callable(handler):
            raise DomainValidationError('Unknown operation.')
        with self.transaction_factory() as connection:
            return handler(connection, payload)

    def initialize_catalogs(self):
        with self.transaction_factory() as c:
            for table, column, values in (
                ('artifact_type', 'type_name', ArtifactType),
                ('trace_link_kind', 'kind_name', TraceLinkKind),
                ('trace_status', 'status_name', TraceStatus),
            ):
                for item in values:
                    c.cursor().execute(
                        f'IF NOT EXISTS (SELECT 1 FROM {table} WITH (UPDLOCK,HOLDLOCK) WHERE {column}=?) '
                        f'INSERT INTO {table} ({column}) VALUES (?)', item.value, item.value)

    def _workspace(self, c, p):
        catalogs = {
            'types': rows(c, 'SELECT * FROM artifact_type ORDER BY artifact_type_id'),
            'kinds': rows(c, 'SELECT * FROM trace_link_kind ORDER BY link_kind_id'),
            'statuses': rows(c, 'SELECT * FROM trace_status ORDER BY trace_status_id'),
        }
        artifacts = rows(c, 'SELECT a.*, t.type_name FROM artifact a JOIN artifact_type t ON t.artifact_type_id=a.artifact_type_id ORDER BY a.artifact_id')
        people = rows(c, 'SELECT * FROM stakeholder ORDER BY name, stakeholder_id')
        links = rows(c, 'SELECT l.*, k.kind_name, s.status_name, a.name source_name, b.name target_name FROM traceability_link l JOIN trace_link_kind k ON k.link_kind_id=l.link_kind_id JOIN trace_status s ON s.trace_status_id=l.trace_status_id JOIN artifact a ON a.artifact_id=l.source_artifact_id JOIN artifact b ON b.artifact_id=l.target_artifact_id ORDER BY l.link_id')
        rules = rows(c, 'SELECT * FROM traceability_rule ORDER BY rule_id')
        for rule in rules:
            rule['allowed_link_kind_ids'] = [r['link_kind_id'] for r in rows(c, 'SELECT link_kind_id FROM rule_allowed_link_kind_junction WHERE rule_id=?', rule['rule_id'])]
            rule['allowed_artifact_type_ids'] = [r['artifact_type_id'] for r in rows(c, 'SELECT artifact_type_id FROM trace_rule_artifacttype_junction WHERE rule_id=?', rule['rule_id'])]
        evidence = rows(c, 'SELECT e.*, s.name creator_name, t.[year], t.[month], t.[day], t.[hour], t.[minute] FROM trace_evidence e JOIN stakeholder s ON s.stakeholder_id=e.created_by_stakeholder_id JOIN structured_timestamp t ON t.ts_id=e.ts_recorded_at ORDER BY e.evidence_id')
        versions = rows(c, 'SELECT v.*, s.name creator_name, a.name artifact_name, t.[year], t.[month], t.[day], t.[hour], t.[minute] FROM artifact_version v JOIN artifact a ON a.artifact_id=v.artifact_id JOIN stakeholder s ON s.stakeholder_id=v.created_by_stakeholder_id JOIN structured_timestamp t ON t.ts_id=v.ts_created_at ORDER BY t.[year] DESC,t.[month] DESC,t.[day] DESC,t.[hour] DESC,t.[minute] DESC,v.version_id')
        counts = {table: rows(c, f'SELECT COUNT(*) n FROM {table}')[0]['n'] for table in TABLES}
        return dict(catalogs=catalogs, artifacts=artifacts, stakeholders=people, links=links,
                    rules=rules, evidence=evidence, versions=versions, table_counts=counts,
                    assignments=rows(c, 'SELECT * FROM req_stakeholder_junction'),
                    requirements=rows(c, 'SELECT * FROM artifact_requirement'))

    def _create_typed_artifact(self, c, p):
        type_row = rows(c, 'SELECT type_name FROM artifact_type WHERE artifact_type_id=?', p['base']['artifact_type_id'])
        if not type_row:
            raise DomainValidationError('Select an existing artifact type.')
        expected = SUBTYPES.get(type_row[0]['type_name'])
        subtype = p.get('subtype')
        if expected and (not subtype or subtype['subtype'] != expected):
            raise DomainValidationError('The selected artifact type requires its matching subtype.')
        if not expected and subtype:
            raise DomainValidationError('This modeled type uses only the base artifact table.')
        self._store_artifact(c, p['base'])
        if subtype:
            self._store_artifact_subtype(c, subtype)
        return {'artifact_id': p['base']['artifact_id'], 'created': True, 'subtype': expected}

    def _store_artifact_subtype(self, c, p):
        artifact = rows(c, 'SELECT a.name,t.type_name FROM artifact a JOIN artifact_type t ON t.artifact_type_id=a.artifact_type_id WHERE artifact_id=?', p['artifact_id'])
        if not artifact or SUBTYPES.get(artifact[0]['type_name']) != p['subtype']:
            raise DomainValidationError('Subtype must match the stored artifact type.')
        if any(rows(c, f'SELECT artifact_id FROM artifact_{s} WHERE artifact_id=?', p['artifact_id']) for s in SUBTYPES.values()):
            raise DomainValidationError('This artifact already has a subtype record.')
        if p['subtype'] == 'hardware':
            p = {**p, 'name': artifact[0]['name']}
        return super()._store_artifact_subtype(c, p)

    def _create_proposed_link(self, c, p):
        from application.services import TraceLinkService
        from webapp.service import PayloadCollector
        proposed = rows(c, "SELECT trace_status_id FROM trace_status WHERE status_name='PROPOSED'")[0]['trace_status_id']
        if p['trace_status_id'] != proposed:
            raise DomainValidationError('New links start as PROPOSED. Run rule validation to set VALID or BROKEN.')
        collector = PayloadCollector()
        TraceLinkService(collector).createTraceLink(p)
        return self._create_trace_link(c, collector.record)

    def _validate_trace_link(self, c, p):
        """FR-04 / UC-008: hydrate CL-003 and call CL-007 via CL-005."""
        found = rows(c, 'SELECT * FROM traceability_rule WHERE rule_id=?', p['rule_id'])
        if not found:
            raise DomainValidationError('The selected rule does not exist.')
        permitted_kinds = {TraceLinkKind(r['kind_name']) for r in rows(c, 'SELECT k.kind_name FROM rule_allowed_link_kind_junction j JOIN trace_link_kind k ON k.link_kind_id=j.link_kind_id WHERE j.rule_id=?', p['rule_id'])}
        permitted_types = {ArtifactType(r['type_name']) for r in rows(c, 'SELECT t.type_name FROM trace_rule_artifacttype_junction j JOIN artifact_type t ON t.artifact_type_id=j.artifact_type_id WHERE j.rule_id=?', p['rule_id'])}
        rule = TraceabilityRule(p['rule_id'], permitted_kinds, permitted_types, found[0]['rule_description'])
        artifacts = []
        for key in ('source_artifact_id', 'target_artifact_id'):
            found = rows(c, 'SELECT a.*,t.type_name FROM artifact a JOIN artifact_type t ON t.artifact_type_id=a.artifact_type_id WHERE artifact_id=?', p[key])
            if not found:
                raise DomainValidationError('Source and target must be existing artifacts.')
            a = found[0]
            artifacts.append(Artifact(a['artifact_id'], a['name'], a['location_uri'], a['description'], ArtifactType(a['type_name'])))
        kind = rows(c, 'SELECT kind_name FROM trace_link_kind WHERE link_kind_id=?', p['link_kind_id'])
        if not kind:
            raise DomainValidationError('Select an existing link kind.')
        link = TraceabilityLink(p.get('link_id', 'eligibility-check'), TraceLinkKind(kind[0]['kind_name']))
        valid = link.validate(rule, *artifacts)
        if p.get('link_id'):
            stored = rows(c, 'SELECT * FROM traceability_link WITH (UPDLOCK) WHERE link_id=?', p['link_id'])
            if not stored:
                raise DomainValidationError('The link does not exist.')
            stored = stored[0]
            if any(stored[k] != p[k] for k in ('source_artifact_id', 'target_artifact_id', 'link_kind_id')):
                raise DomainValidationError('Validation inputs do not match the stored link.')
            status = rows(c, 'SELECT status_name FROM trace_status WHERE trace_status_id=?', stored['trace_status_id'])[0]['status_name']
            if status == 'OBSOLETE':
                raise DomainValidationError('An obsolete link cannot be revalidated.')
            c.cursor().execute('UPDATE traceability_link SET trace_status_id=(SELECT trace_status_id FROM trace_status WHERE status_name=?) WHERE link_id=?', link.status.value, p['link_id'])
        return {'valid': valid, 'rule_id': rule.ruleId, 'status': link.status.value,
                'reason': 'Permitted link kind and both endpoint types.' if valid else 'Self-link, disallowed kind, or endpoint type.',
                'persisted': bool(p.get('link_id')), 'owner': 'TraceabilityLink.validate → TraceabilityRule.isLinkValid'}

    def _update_link_status(self, c, p):
        found = rows(c, 'SELECT l.*,k.kind_name,s.status_name FROM traceability_link l WITH (UPDLOCK) JOIN trace_link_kind k ON k.link_kind_id=l.link_kind_id JOIN trace_status s ON s.trace_status_id=l.trace_status_id WHERE link_id=?', p['link_id'])
        if not found:
            raise DomainValidationError('The link does not exist.')
        row = found[0]
        link = TraceabilityLink(row['link_id'], TraceLinkKind(row['kind_name']), TraceStatus(row['status_name']))
        # VALID is only set by rule validation; status editor can mark broken/obsolete.
        if p['status'] not in ('BROKEN', 'OBSOLETE'):
            raise DomainValidationError('Use rule validation to set VALID.')
        link.updateStatus(TraceStatus(p['status']))
        c.cursor().execute('UPDATE traceability_link SET trace_status_id=(SELECT trace_status_id FROM trace_status WHERE status_name=?) WHERE link_id=?', link.status.value, link.linkId)
        return {'link_id': link.linkId, 'status': link.status.value}

    def _generate_traceability_report(self, c, p):
        return {'rows': rows(c, 'SELECT l.link_id,sa.artifact_id source_id,sa.name source_name,ta.artifact_id target_id,ta.name target_name,k.kind_name,s.status_name,e.evidence_id,e.rationale,e.notes,e.created_by_stakeholder_id FROM traceability_link l JOIN artifact sa ON sa.artifact_id=l.source_artifact_id JOIN artifact ta ON ta.artifact_id=l.target_artifact_id JOIN trace_link_kind k ON k.link_kind_id=l.link_kind_id JOIN trace_status s ON s.trace_status_id=l.trace_status_id LEFT JOIN trace_evidence e ON e.trace_link_id=l.link_id ORDER BY l.link_id,e.evidence_id')}

    def _artifact_history(self, c, p):
        if not rows(c, 'SELECT artifact_id FROM artifact WHERE artifact_id=?', p['artifact_id']):
            raise DomainValidationError('The artifact does not exist.')
        return {'versions': rows(c, 'SELECT v.*,s.name creator_name,t.[year],t.[month],t.[day],t.[hour],t.[minute] FROM artifact_version v JOIN stakeholder s ON s.stakeholder_id=v.created_by_stakeholder_id JOIN structured_timestamp t ON t.ts_id=v.ts_created_at WHERE v.artifact_id=? ORDER BY t.[year],t.[month],t.[day],t.[hour],t.[minute],v.version_id', p['artifact_id'])}

    def _schema(self, c, p):
        table = p['table']
        if table not in TABLES:
            raise DomainValidationError('Unknown modeled table.')
        return {'table': table,
                'columns': rows(c, 'SELECT COLUMN_NAME name,DATA_TYPE type,CHARACTER_MAXIMUM_LENGTH length,IS_NULLABLE nullable FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA=\'dbo\' AND TABLE_NAME=? ORDER BY ORDINAL_POSITION', table),
                'rows': rows(c, f'SELECT TOP (100) * FROM [{table}]'),
                'foreign_keys': rows(c, 'SELECT fk.name, pc.name column_name, OBJECT_NAME(fk.referenced_object_id) referenced_table,rc.name referenced_column,fk.delete_referential_action_desc delete_action FROM sys.foreign_keys fk JOIN sys.foreign_key_columns fkc ON fk.object_id=fkc.constraint_object_id JOIN sys.columns pc ON pc.object_id=fkc.parent_object_id AND pc.column_id=fkc.parent_column_id JOIN sys.columns rc ON rc.object_id=fkc.referenced_object_id AND rc.column_id=fkc.referenced_column_id WHERE fk.parent_object_id=OBJECT_ID(?)', 'dbo.'+table)}

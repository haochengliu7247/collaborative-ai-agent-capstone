"""UI application boundary. FR-01..FR-13 delegate to existing class services."""
import re
from datetime import datetime
import traceability_service as fr
from domain.errors import DomainValidationError


def text(p, key, limit=10000, required=True):
    value = p.get(key)
    if value is None and not required:
        return None
    if not isinstance(value, str) or (required and not value.strip()):
        raise DomainValidationError(f'{key}: enter a text value.')
    value = value.strip()
    if len(value) > limit:
        raise DomainValidationError(f'{key}: maximum {limit} characters.')
    if key.endswith('_id') and key != 'contact_id' and value and not re.fullmatch(r'[A-Za-z0-9_.:-]+', value):
        raise DomainValidationError(f'{key}: use letters, digits, dot, colon, underscore or hyphen.')
    return value or None


def integer(p, key):
    value = p.get(key)
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise DomainValidationError(f'{key}: select an existing value.')
    return value


def timestamp(p):
    value = p.get('timestamp')
    if not isinstance(value, dict):
        raise DomainValidationError('timestamp: a structured timestamp is required.')
    if any(type(value.get(k)) is not int for k in ('year', 'month', 'day', 'hour', 'minute')):
        raise DomainValidationError('timestamp: year, month, day, hour and minute must be integers.')
    try:
        if not 1000 <= value['year'] <= 9999:
            raise ValueError()
        datetime(**{k: value[k] for k in ('year', 'month', 'day', 'hour', 'minute')})
    except ValueError:
        raise DomainValidationError('timestamp: enter a real calendar date, year 1000–9999.')
    return {k: value[k] for k in ('year', 'month', 'day', 'hour', 'minute')}


class PayloadCollector:
    """Capture domain-validated records before one atomic base/subtype write."""
    def __init__(self): self.record = None
    def execute(self, operation, payload):
        self.record = payload
        return payload


class ConsoleService:
    def __init__(self, repository): self.repository = repository

    def execute(self, action, p):
        if not isinstance(p, dict):
            raise DomainValidationError('Request body must be a JSON object.')
        if action == 'create_artifact':
            base = {k: text(p,k,n,k!='description') for k,n in [('artifact_id',64),('name',120),('location_uri',255),('description',10000)]}
            base['artifact_type_id'] = integer(p,'artifact_type_id')
            collector = PayloadCollector()
            fr.store_artifact(collector, base)
            base_record = collector.record
            subtype_record = None
            if p.get('subtype'):
                subtype = text(p,'subtype',20)
                extras = {k:text(p,k,n,False) for k,n in [('priority',20),('modeling_tool',80),('language',50),('test_type',50),('part_number',80),('file_format',30)]}
                fr.store_artifact_subtype(collector, {**base,**extras,'subtype':subtype})
                subtype_record = collector.record
            return self.repository.execute('create_typed_artifact', {'base':base_record,'subtype':subtype_record})
        if action == 'update_description':
            return fr.update_artifact_description(self.repository, {'artifact_id':text(p,'artifact_id',64),'description':text(p,'description')})
        if action == 'store_stakeholder':
            data = {k:text(p,k,n,k in ('stakeholder_id','name','contact_id')) for k,n in [('stakeholder_id',64),('name',100),('title',100),('role',80),('affiliation',120),('contact_id',100)]}
            return fr.store_stakeholder(self.repository, data)
        if action == 'assign_stakeholder':
            return fr.assign_stakeholder_to_requirement(self.repository, {k:text(p,k,64) for k in ('req_artifact_id','stakeholder_id')})
        if action == 'record_version':
            data = {k:text(p,k,64) for k in ('version_id','artifact_id','created_by_stakeholder_id')}
            data.update(change_comment=text(p,'change_comment'),timestamp=timestamp(p))
            return fr.record_artifact_version(self.repository, data)
        if action == 'store_evidence':
            data = {k:text(p,k,64) for k in ('evidence_id','trace_link_id','created_by_stakeholder_id')}
            data.update(rationale=text(p,'rationale'),notes=text(p,'notes',10000,False),timestamp=timestamp(p))
            return fr.store_trace_evidence(self.repository, data)
        if action == 'maintain_rule':
            data = dict(rule_id=text(p,'rule_id',64), rule_description=text(p,'rule_description'))
            for key in ('allowed_link_kind_ids','allowed_artifact_type_ids'):
                values = p.get(key)
                if not isinstance(values,list) or not values or any(type(v) is not int or v < 1 for v in values):
                    raise DomainValidationError(f'{key}: select at least one value.')
                data[key] = sorted(set(values))
            return fr.maintain_traceability_rule(self.repository, data)
        if action in ('create_link','validate_link'):
            data = {k:text(p,k,64) for k in ('source_artifact_id','target_artifact_id')}
            data['link_kind_id'] = integer(p,'link_kind_id')
            if action == 'create_link':
                if data['source_artifact_id'] == data['target_artifact_id']:
                    raise DomainValidationError('A trace link must have different source and target artifacts.')
                data.update(link_id=text(p,'link_id',64),trace_status_id=integer(p,'trace_status_id'))
                return self.repository.execute('create_proposed_link', data)
            data['rule_id'] = text(p,'rule_id',64)
            if p.get('link_id'):
                data['link_id'] = text(p,'link_id',64)
            return fr.validate_trace_link(self.repository, data)
        if action == 'update_status':
            return self.repository.execute('update_link_status',dict(link_id=text(p,'link_id',64),status=text(p,'status',20)))
        raise DomainValidationError('Unknown application action.')

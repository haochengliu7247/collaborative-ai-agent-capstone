"""Add labeled, non-historical demonstration data through application services.

Only absent UI-DEMO-* records are created. Existing records are never changed.
The browser acceptance already creates ENG, REQ, CODE, L1, RULE, V1 and E1.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'outputs/assignment5_coding/generated_application'))
from webapp.app import load_settings
from webapp.repository import ConsoleRepository
from webapp.service import ConsoleService


def main():
    load_settings();repo=ConsoleRepository();service=ConsoleService(repo)
    data=repo.execute('workspace',{})
    types={r['type_name']:r['artifact_type_id'] for r in data['catalogs']['types']}
    kinds={r['kind_name']:r['link_kind_id'] for r in data['catalogs']['kinds']}
    proposed=next(r['trace_status_id'] for r in data['catalogs']['statuses'] if r['status_name']=='PROPOSED')
    existing={a['artifact_id'] for a in data['artifacts']}
    for suffix,name,typ,sub,extra in [
        ('MODEL','Traceability architecture','ARCHITECTURE_MODEL','model',{'modeling_tool':'Eclipse Papyrus'}),
        ('TEST','Validation test specification','TEST_CASE','test',{'test_type':'Integration'}),
        ('HW','Workstation hardware specification','HARDWARE_SPEC','hardware',{'part_number':'DEMO-WS-01'}),
        ('DOC','Engineering review report','DOCUMENT','document',{'file_format':'PDF'}),
    ]:
        aid='UI-DEMO-'+suffix
        if aid not in existing:
            service.execute('create_artifact',dict(artifact_id=aid,name=name,location_uri='urn:ui-demo:'+suffix.lower(),artifact_type_id=types[typ],subtype=sub,description='Demonstration record for runnable UI acceptance; not a historical agent output.',**extra))
    existing_links={l['link_id'] for l in data['links']}
    for n,source,target,kind in [(2,'MODEL','REQ','REFINES'),(3,'CODE','MODEL','IMPLEMENTS'),(4,'TEST','CODE','VERIFIES'),(5,'TEST','REQ','VERIFIES'),(6,'HW','REQ','SATISFIES'),(7,'DOC','MODEL','REFINES')]:
        lid='UI-DEMO-L'+str(n)
        if lid not in existing_links:
            payload=dict(link_id=lid,source_artifact_id='UI-DEMO-'+source,target_artifact_id='UI-DEMO-'+target,link_kind_id=kinds[kind],trace_status_id=proposed)
            service.execute('create_link',payload)
            service.execute('validate_link',{**payload,'rule_id':'UI-DEMO-RULE'})
    final=repo.execute('workspace',{})
    print({k:len(final[k]) for k in ['artifacts','links','stakeholders','versions','evidence']})


if __name__=='__main__':main()

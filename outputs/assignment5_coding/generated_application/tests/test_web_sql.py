"""Opt-in real SQL Server acceptance. All test records are rolled back."""
import os
import sys
import uuid
from contextlib import contextmanager
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).parents[1]))
from webapp.app import create_app, load_settings
from webapp.repository import ConsoleRepository
from sqlserver_database import connection_string
import pyodbc

pytestmark=pytest.mark.skipif(os.getenv('TMS_RUN_SQL_TESTS')!='1',reason='Set TMS_RUN_SQL_TESTS=1 for rollback-only SQL Server integration')


@pytest.fixture
def context(tmp_path):
    load_settings()
    conn=pyodbc.connect(connection_string(),autocommit=False)
    @contextmanager
    def request_transaction():
        conn.cursor().execute('SAVE TRANSACTION ui_request')
        try: yield conn
        except Exception:
            conn.cursor().execute('ROLLBACK TRANSACTION ui_request')
            raise
    repo=ConsoleRepository(request_transaction)
    repo.initialize_catalogs()
    app=create_app({'TESTING':True,'RUNTIME_DIR':str(tmp_path)},repo)
    c=app.test_client();c.get('/setup')
    def token():
        with c.session_transaction() as s:return s['csrf']
    c.post('/setup',data={'csrf':token(),'username':'sqltester','password':'SQL-Integration-Password-2468','confirm':'SQL-Integration-Password-2468'})
    prefix='UITEST-'+uuid.uuid4().hex[:9]
    def call(action,payload,expected=200):
        r=c.post('/api/actions/'+action,json=payload,headers={'X-CSRF-Token':token()})
        assert r.status_code==expected,(action,r.status_code,r.get_json())
        return r.get_json()
    try:yield c,call,prefix,conn
    finally:conn.rollback();conn.close()


def prepare(context):
    c,call,prefix,conn=context
    workspace=c.get('/api/workspace').get_json()
    types={r['type_name']:r['artifact_type_id'] for r in workspace['catalogs']['types']}
    kinds={r['kind_name']:r['link_kind_id'] for r in workspace['catalogs']['kinds']}
    proposed=next(r['trace_status_id'] for r in workspace['catalogs']['statuses'] if r['status_name']=='PROPOSED')
    call('store_stakeholder',{'stakeholder_id':prefix+'-S','name':'Acceptance tester','contact_id':prefix+'@test.local'})
    for suffix,name,typ,sub in [('R','Requirement','REQUIREMENT_SPEC','requirement'),('C','Source code','SOURCE_CODE','code')]:
        call('create_artifact',{'artifact_id':prefix+'-'+suffix,'name':name,'location_uri':'urn:test:'+suffix,'artifact_type_id':types[typ],'subtype':sub,'priority':'HIGH','language':'Python'})
    return types,kinds,proposed


def test_full_live_workflow(context):
    c,call,p,conn=context;types,kinds,proposed=prepare(context)
    call('update_description',{'artifact_id':p+'-R','description':'Acceptance-tested requirement'})
    stamp={'year':2026,'month':11,'day':4,'hour':10,'minute':30}
    call('record_version',{'version_id':p+'-V','artifact_id':p+'-R','created_by_stakeholder_id':p+'-S','change_comment':'Reviewed baseline','timestamp':stamp})
    history=c.get('/api/history/'+p+'-R').get_json()['versions']
    assert len(history)==1 and history[0]['change_comment']=='Reviewed baseline'
    call('assign_stakeholder',{'req_artifact_id':p+'-R','stakeholder_id':p+'-S'})
    call('maintain_rule',{'rule_id':p+'-RULE','rule_description':'Code implements requirement','allowed_link_kind_ids':[kinds['IMPLEMENTS']],'allowed_artifact_type_ids':[types['SOURCE_CODE'],types['REQUIREMENT_SPEC']]})
    link={'link_id':p+'-L','source_artifact_id':p+'-C','target_artifact_id':p+'-R','link_kind_id':kinds['IMPLEMENTS'],'trace_status_id':proposed}
    call('create_link',link)
    result=call('validate_link',{**link,'rule_id':p+'-RULE'})['result']
    assert result['valid'] and result['persisted'] and result['status']=='VALID'
    assert result['owner'].endswith('TraceabilityRule.isLinkValid')
    call('store_evidence',{'evidence_id':p+'-E','trace_link_id':p+'-L','rationale':'Implementation reviewed','notes':'Names and notes retained','created_by_stakeholder_id':p+'-S','timestamp':stamp})
    report=c.get('/api/report').get_json()['rows'];row=next(r for r in report if r['link_id']==p+'-L')
    assert row['source_name']=='Source code' and row['target_name']=='Requirement' and row['notes']=='Names and notes retained'
    csv=c.get('/api/report?format=csv')
    assert csv.status_code==200 and p+'-L' in csv.get_data(as_text=True)
    snapshot=c.get('/api/workspace').get_json()
    assert next(l for l in snapshot['links'] if l['link_id']==p+'-L')['status_name']=='VALID'
    call('update_status',{'link_id':p+'-L','status':'OBSOLETE'})
    call('validate_link',{**link,'rule_id':p+'-RULE'},400)


def test_duplicate_and_atomic_subtype_rollback(context):
    c,call,p,conn=context;types,kinds,proposed=prepare(context)
    base={'artifact_id':p+'-R','name':'Duplicate','location_uri':'urn:test','artifact_type_id':types['REQUIREMENT_SPEC'],'subtype':'requirement'}
    call('create_artifact',base,409)
    call('create_artifact',{**base,'artifact_id':p+'-BAD','subtype':'code'},400)
    assert conn.cursor().execute('SELECT COUNT(*) FROM artifact WHERE artifact_id=?',p+'-BAD').fetchone()[0]==0
    assert conn.cursor().execute('SELECT name FROM artifact WHERE artifact_id=?',p+'-R').fetchone()[0]=='Requirement'


def test_bad_creator_rolls_back_timestamp(context):
    c,call,p,conn=context;prepare(context)
    before=conn.cursor().execute('SELECT COUNT(*) FROM structured_timestamp').fetchone()[0]
    call('record_version',{'version_id':p+'-V','artifact_id':p+'-R','created_by_stakeholder_id':p+'-MISSING','change_comment':'Must roll back','timestamp':{'year':2026,'month':11,'day':4,'hour':11,'minute':15}},409)
    assert conn.cursor().execute('SELECT COUNT(*) FROM structured_timestamp').fetchone()[0]==before
    assert conn.cursor().execute('SELECT COUNT(*) FROM artifact_version WHERE version_id=?',p+'-V').fetchone()[0]==0


def test_domain_self_pair_and_disallowed_kind(context):
    c,call,p,conn=context;types,kinds,proposed=prepare(context)
    call('maintain_rule',{'rule_id':p+'-RULE','rule_description':'Only implements','allowed_link_kind_ids':[kinds['IMPLEMENTS']],'allowed_artifact_type_ids':[types['SOURCE_CODE'],types['REQUIREMENT_SPEC']]})
    query={'source_artifact_id':p+'-C','target_artifact_id':p+'-R','rule_id':p+'-RULE','link_kind_id':kinds['IMPLEMENTS']}
    assert call('validate_link',{**query,'target_artifact_id':p+'-C'})['result']['valid'] is False
    assert call('validate_link',{**query,'link_kind_id':kinds['VERIFIES']})['result']['valid'] is False
    assert call('validate_link',query)['result']['valid'] is True


def test_all_19_schema_views_and_no_arbitrary_sql(context):
    c,call,p,conn=context
    snapshot=c.get('/api/workspace').get_json()
    assert len(snapshot['table_counts'])==19
    for table in snapshot['table_counts']:
        data=c.get('/api/schema/'+table)
        assert data.status_code==200 and data.get_json()['columns']
    assert c.get('/api/schema/sys.tables').status_code==400


def test_all_six_subtypes_and_base_only_types(context):
    c,call,p,conn=context
    types={r['type_name']:r['artifact_type_id'] for r in c.get('/api/workspace').get_json()['catalogs']['types']}
    for i,(typ,subtype,field,value) in enumerate([
        ('REQUIREMENT_SPEC','requirement','priority','HIGH'),('ARCHITECTURE_MODEL','model','modeling_tool','Papyrus'),
        ('SOURCE_CODE','code','language','Python'),('TEST_CASE','test','test_type','Integration'),
        ('HARDWARE_SPEC','hardware','part_number','P-001'),('DOCUMENT','document','file_format','PDF')]):
        call('create_artifact',{'artifact_id':p+str(i),'name':'Subtype '+subtype,'location_uri':'urn:test','artifact_type_id':types[typ],'subtype':subtype,field:value})
        assert conn.cursor().execute(f'SELECT COUNT(*) FROM artifact_{subtype} WHERE artifact_id=?',p+str(i)).fetchone()[0]==1
    for typ in ('SIMULATION_OUTPUT','INTERFACE_DEFINITION'):
        call('create_artifact',{'artifact_id':p+typ,'name':typ,'location_uri':'urn:test','artifact_type_id':types[typ]})

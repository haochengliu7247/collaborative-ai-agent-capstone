"""HTTP/security and input-boundary tests without a database substitute UI."""
import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).parents[1]))
from webapp.app import create_app
from webapp.service import ConsoleService, timestamp
from domain.errors import DomainValidationError


class RecordingRepository:
    def __init__(self): self.calls=[]
    def execute(self, operation, payload):
        self.calls.append((operation,payload))
        return {'rows':[]} if operation=='generate_traceability_report' else {'ok':True}


@pytest.fixture
def app(tmp_path):
    return create_app({'TESTING':True,'RUNTIME_DIR':str(tmp_path)},RecordingRepository())


def token(client):
    with client.session_transaction() as session: return session['csrf']


def login(client):
    client.get('/setup')
    return client.post('/setup',data={'csrf':token(client),'username':'testoperator','password':'Local-Test-Password-2468','confirm':'Local-Test-Password-2468'})


def test_api_requires_login(app):
    client=app.test_client()
    assert client.get('/api/workspace').status_code==401
    assert client.get('/').status_code==302


def test_setup_login_logout(app):
    c=app.test_client()
    assert login(c).status_code==302
    assert c.get('/').status_code==200
    assert b'TraceLab' in c.get('/').data
    assert c.post('/logout',data={'csrf':token(c)}).status_code==302
    assert c.get('/api/workspace').status_code==401
    assert c.post('/login',data={'csrf':token(c),'username':'testoperator','password':'wrong'}).status_code==401
    assert c.post('/login',data={'csrf':token(c),'username':'testoperator','password':'Local-Test-Password-2468'}).status_code==302


def test_no_csrf_no_write(app):
    c=app.test_client();login(c)
    assert c.post('/api/actions/store_stakeholder',json={'stakeholder_id':'X'}).status_code==403
    assert app.extensions['tms_repository'].calls==[]


def test_setup_password_validation_and_one_time(app):
    c=app.test_client();c.get('/setup')
    assert c.post('/setup',data={'csrf':token(c),'username':'abc','password':'short','confirm':'short'}).status_code==400
    assert login(c).status_code==302
    assert c.get('/setup').status_code==302
    assert 'password_hash' in app.extensions['tms_auth'].read()
    assert 'Local-Test-Password' not in app.extensions['tms_auth'].path.read_text()


def test_rate_limit(app):
    c=app.test_client();login(c);c.post('/logout',data={'csrf':token(c)});c.get('/login')
    for _ in range(8): c.post('/login',data={'csrf':token(c),'username':'testoperator','password':'wrong'})
    response=c.post('/login',data={'csrf':token(c),'username':'testoperator','password':'Local-Test-Password-2468'})
    assert response.status_code==401
    assert b'Too many attempts' in response.data


def test_password_rotation_revokes_other_session(app):
    a=app.test_client();b=app.test_client();login(a);b.get('/login')
    b.post('/login',data={'csrf':token(b),'username':'testoperator','password':'Local-Test-Password-2468'})
    response=a.post('/api/account/password',headers={'X-CSRF-Token':token(a)},json={'old_password':'Local-Test-Password-2468','new_password':'Changed-Password-5791'})
    assert response.status_code==200
    assert b.get('/api/workspace').status_code==401
    assert a.get('/api/workspace').status_code==200


def test_security_headers_and_loopback(app):
    c=app.test_client();response=c.get('/health')
    assert response.headers['X-Frame-Options']=='DENY'
    assert "script-src 'self'" in response.headers['Content-Security-Policy']
    assert c.get('/health',environ_base={'REMOTE_ADDR':'10.0.0.2'}).status_code==403
    assert c.get('/health',headers={'Host':'attacker.invalid'}).status_code==400


@pytest.mark.parametrize('value',[None,[],{'year':500,'month':1,'day':1,'hour':0,'minute':0},{'year':2026,'month':2,'day':30,'hour':0,'minute':0},{'year':2026,'month':1,'day':1,'hour':24,'minute':0},{'year':True,'month':1,'day':1,'hour':0,'minute':0}])
def test_timestamp_rejections(value):
    with pytest.raises(DomainValidationError): timestamp({'timestamp':value})


def test_atomic_payload_uses_modeled_subclass():
    repo=RecordingRepository();service=ConsoleService(repo)
    service.execute('create_artifact',{'artifact_id':'A1','name':'Safety requirement','location_uri':'urn:req:1','artifact_type_id':1,'subtype':'requirement','priority':'HIGH'})
    operation,payload=repo.calls[0]
    assert operation=='create_typed_artifact'
    assert payload['subtype']['priority']=='HIGH'
    assert payload['base']['artifact_id']==payload['subtype']['artifact_id']


@pytest.mark.parametrize('action,payload',[
 ('create_artifact',{'artifact_id':"A'; DROP TABLE artifact;--"}),
 ('create_artifact',{'artifact_id':'A','name':'x'*121,'location_uri':'u','artifact_type_id':1}),
 ('create_link',{'source_artifact_id':'A','target_artifact_id':'A','link_kind_id':1}),
 ('maintain_rule',{'rule_id':'R','rule_description':'Rule','allowed_link_kind_ids':[],'allowed_artifact_type_ids':[1]}),
 ('maintain_rule',{'rule_id':'R','rule_description':'Rule','allowed_link_kind_ids':[True],'allowed_artifact_type_ids':[1]}),
 ('record_version',{'version_id':'V','artifact_id':'A','created_by_stakeholder_id':'S','change_comment':''}),
 ('unknown',{}),('store_stakeholder',[]),
])
def test_invalid_inputs_are_not_written(action,payload):
    repo=RecordingRepository()
    with pytest.raises(DomainValidationError): ConsoleService(repo).execute(action,payload)
    assert repo.calls==[]


def test_csv_formula_injection_and_notes(app):
    class ReportRepo:
        def execute(self,*args): return {'rows':[{'link_id':'L','source_name':'=1+1','notes':'@SUM(A1)','rationale':'Evidence'}]}
    app.extensions['tms_repository'] # Routes deliberately bind to construction-time repository.
    other=create_app({'TESTING':True,'RUNTIME_DIR':app.config['RUNTIME_DIR']},ReportRepo())
    c=other.test_client();c.get('/setup')
    if not other.extensions['tms_auth'].read(): login(c)
    else: c.post('/login',data={'csrf':token(c),'username':'testoperator','password':'Local-Test-Password-2468'})
    r=c.get('/api/report?format=csv')
    assert r.status_code==200
    assert "'=1+1" in r.get_data(as_text=True)
    assert "'@SUM(A1)" in r.get_data(as_text=True)


def test_bad_json_and_unknown_operation(app):
    c=app.test_client();login(c);headers={'X-CSRF-Token':token(c)}
    assert c.post('/api/actions/unknown',json={},headers=headers).status_code==400
    assert c.post('/api/actions/create_artifact',data='{',content_type='application/json',headers=headers).status_code==400

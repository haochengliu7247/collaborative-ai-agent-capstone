"""Local-only Flask routes, authentication, CSRF, and typed UI service boundary."""
from __future__ import annotations
import csv
import io
import json
import os
import re
import secrets
import threading
import time
from datetime import timedelta
from pathlib import Path
import pyodbc
from flask import Flask, jsonify, render_template, request, session, redirect, url_for, Response
from werkzeug.exceptions import HTTPException
from werkzeug.security import generate_password_hash, check_password_hash
from domain.errors import DomainValidationError, DomainStateError
from sqlserver_database import DatabaseConfigurationError
from webapp.repository import ConsoleRepository
from webapp.service import ConsoleService

BASE = Path(__file__).resolve().parents[1]


def load_settings():
    """Read local SQL settings; existing process environment takes precedence."""
    env = BASE / '.env'
    if env.exists():
        for line in env.read_text(encoding='utf-8-sig').splitlines():
            if '=' in line and not line.lstrip().startswith('#'):
                key,value = line.split('=',1)
                if key.startswith('TMS_'):
                    os.environ.setdefault(key.strip(),value.strip().strip('"'))


class LocalAuth:
    """Supporting single-operator login, separate from business Stakeholder data."""
    def __init__(self, directory):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True,exist_ok=True)
        self.path = self.directory/'operator.json'
        self.lock = threading.Lock()
        self.attempts = {}

    def read(self):
        return json.loads(self.path.read_text(encoding='utf-8')) if self.path.exists() else None

    def create(self, username, password):
        if not re.fullmatch(r'[A-Za-z0-9_.-]{3,40}',username):
            raise DomainValidationError('Username: 3–40 letters, digits, dot, hyphen or underscore.')
        if len(password) < 12 or len(password) > 128:
            raise DomainValidationError('Password: use 12–128 characters.')
        with self.lock:
            if self.path.exists():
                raise DomainValidationError('The local account is already configured.')
            data = {'username':username,'password_hash':generate_password_hash(password),'version':secrets.token_hex(16)}
            with self.path.open('x',encoding='utf-8') as f:
                json.dump(data,f)
        return data

    def verify(self, username, password, address):
        with self.lock:
            now = time.monotonic()
            attempts = [t for t in self.attempts.get(address,[]) if now-t < 300]
            self.attempts[address] = attempts
            if len(attempts) >= 8:
                return None, 'Too many attempts. Try again in five minutes.'
            data = self.read()
            if data and secrets.compare_digest(username,data['username']) and check_password_hash(data['password_hash'],password):
                self.attempts.pop(address,None)
                return data,None
            attempts.append(now)
            return None,'Incorrect username or password.'

    def change(self, old, new):
        if len(new) < 12 or len(new) > 128:
            raise DomainValidationError('Password: use 12–128 characters.')
        with self.lock:
            data = self.read()
            if not check_password_hash(data['password_hash'],old):
                raise DomainValidationError('Current password is incorrect.')
            data.update(password_hash=generate_password_hash(new),version=secrets.token_hex(16))
            temp = self.path.with_suffix('.tmp')
            temp.write_text(json.dumps(data),encoding='utf-8')
            temp.replace(self.path)
            return data


def create_app(config=None, repository=None):
    load_settings()
    app = Flask(__name__)
    app.config.update(MAX_CONTENT_LENGTH=128*1024, SESSION_COOKIE_HTTPONLY=True,
                      SESSION_COOKIE_SAMESITE='Strict', PERMANENT_SESSION_LIFETIME=timedelta(hours=2),
                      TRUSTED_HOSTS=['127.0.0.1','localhost'],
                      RUNTIME_DIR=str(BASE/'.runtime'), JSON_SORT_KEYS=False)
    if config: app.config.update(config)
    auth = LocalAuth(app.config['RUNTIME_DIR'])
    key = auth.directory/'session.key'
    if not key.exists():
        try:
            with key.open('x',encoding='ascii') as f: f.write(secrets.token_hex(32))
        except FileExistsError: pass
    app.secret_key = key.read_text(encoding='ascii')
    repository = repository or ConsoleRepository()
    app.extensions.update(tms_repository=repository,tms_auth=auth)
    service = ConsoleService(repository)

    @app.before_request
    def guard():
        if request.routing_exception:
            raise request.routing_exception
        if request.remote_addr not in ('127.0.0.1','::1'):
            return jsonify(error='This application accepts loopback connections only.'),403
        if 'csrf' not in session: session['csrf'] = secrets.token_urlsafe(32)
        if request.method in ('POST','PUT','PATCH','DELETE'):
            token = request.headers.get('X-CSRF-Token') or request.form.get('csrf') or ''
            if not secrets.compare_digest(str(token),session['csrf']):
                return jsonify(error='Security token expired. Reload this page and try again.'),403
        if request.endpoint in ('static','login','setup','health'): return None
        data = auth.read()
        if not data or session.get('user') != data['username'] or session.get('auth_version') != data['version']:
            if request.path.startswith('/api/'): return jsonify(error='Sign in to continue.'),401
            return redirect(url_for('login' if data else 'setup'))

    @app.after_request
    def headers(response):
        response.headers.update({
            'X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY',
            'Referrer-Policy':'no-referrer','Cache-Control':'no-store',
            'Content-Security-Policy':"default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'",
        })
        return response

    def establish(data):
        session.clear()
        session.update(user=data['username'],auth_version=data['version'],csrf=secrets.token_urlsafe(32))
        session.permanent = True

    @app.route('/setup',methods=['GET','POST'])
    def setup():
        if auth.read(): return redirect(url_for('login'))
        error = None
        if request.method == 'POST':
            try:
                if request.form.get('password') != request.form.get('confirm'):
                    raise DomainValidationError('Passwords do not match.')
                establish(auth.create(request.form.get('username',''),request.form.get('password','')))
                return redirect(url_for('index'))
            except DomainValidationError as exc: error = str(exc)
        return render_template('login.html',setup=True,error=error),400 if error else 200

    @app.route('/login',methods=['GET','POST'])
    def login():
        if not auth.read(): return redirect(url_for('setup'))
        error = None
        if request.method == 'POST':
            data,error = auth.verify(request.form.get('username',''),request.form.get('password',''),request.remote_addr)
            if data:
                establish(data)
                return redirect(url_for('index'))
        return render_template('login.html',setup=False,error=error),401 if error else 200

    @app.post('/logout')
    def logout():
        session.clear()
        return redirect(url_for('login'))

    @app.get('/')
    def index(): return render_template('index.html',username=session['user'])

    @app.get('/health')
    def health(): return jsonify(status='running',application='TMS local console')

    @app.get('/api/workspace')
    def workspace(): return jsonify(repository.execute('workspace',{}))

    @app.get('/api/report')
    def report():
        from application.services import ReportService
        data = ReportService(repository).generateTraceabilityReport({})
        if request.args.get('format') == 'csv':
            buffer = io.StringIO(newline='')
            fields = ['link_id','source_id','source_name','target_id','target_name','kind_name','status_name','evidence_id','rationale','notes','created_by_stakeholder_id']
            writer = csv.DictWriter(buffer,fieldnames=fields)
            writer.writeheader()
            for row in data['rows']:
                writer.writerow({k:("'"+str(v) if str(v or '').lstrip().startswith(('=','+','-','@')) else v) for k,v in row.items()})
            return Response('\ufeff'+buffer.getvalue(),mimetype='text/csv',headers={'Content-Disposition':'attachment; filename=traceability-report.csv'})
        return jsonify(data)

    @app.get('/api/history/<artifact_id>')
    def history(artifact_id):
        from application.services import HistoryQueryService
        return jsonify(HistoryQueryService(repository).getArtifactHistory({'artifact_id':artifact_id}))

    @app.get('/api/schema/<table>')
    def schema(table): return jsonify(repository.execute('schema',{'table':table}))

    @app.post('/api/actions/<action>')
    def action(action):
        result = service.execute(action,request.get_json())
        return jsonify(result=result,message='Saved to SQL Server.' if action!='validate_link' or result.get('persisted') else 'Eligibility evaluated by domain classes.')

    @app.post('/api/account/password')
    def password():
        p = request.get_json()
        if not isinstance(p,dict) or not all(isinstance(p.get(k),str) for k in ('old_password','new_password')):
            raise DomainValidationError('Enter the current and new passwords.')
        establish(auth.change(p['old_password'],p['new_password']))
        return jsonify(message='Password changed. Sign in again.',reload=True)

    @app.errorhandler(Exception)
    def failure(exc):
        if isinstance(exc,HTTPException): return jsonify(error=exc.description),exc.code
        if isinstance(exc,(DomainValidationError,DomainStateError)): return jsonify(error=str(exc)),400
        if isinstance(exc,(KeyError,ValueError,TypeError)):
            app.logger.warning('Rejected invalid request: %s',type(exc).__name__)
            return jsonify(error='Missing or invalid input. Check all required fields.'),400
        if isinstance(exc,pyodbc.IntegrityError):
            return jsonify(error='Database constraint: duplicate ID/contact, missing reference, or invalid relationship. No partial changes were saved.'),409
        if isinstance(exc,(pyodbc.Error,DatabaseConfigurationError)):
            app.logger.error('Database operation failed: %s',type(exc).__name__)
            return jsonify(error='SQL Server is unavailable or the operation failed. Check the local server and configuration; no partial changes were saved.'),503
        app.logger.exception('Unexpected console failure')
        return jsonify(error='Unexpected application error. Check the local server log.'),500
    return app

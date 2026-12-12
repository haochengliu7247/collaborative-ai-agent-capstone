"""Safe SQL Server provisioning hand-off."""
from hashlib import sha256
from pathlib import Path

def build_request(schema_path: str) -> dict:
    script=Path(schema_path).read_text(encoding="utf-8")
    return {"message_type":"DDL_PROVISION_REQUEST", "tables":19, "script_sha256":sha256(script.encode()).hexdigest(), "execution_status":"PENDING_CONNECTION_CONFIGURATION", "required_configuration":["TMS_SQLSERVER","TMS_DATABASE","TMS_DRIVER","authentication","TLS"]}

"""Microsoft SQL Server connection and transaction adapter for the generated service."""
from __future__ import annotations

import os
from contextlib import contextmanager


class DatabaseConfigurationError(RuntimeError):
    """Raised when SQL Server connection settings are absent."""


def connection_string() -> str:
    server = os.getenv("TMS_SQLSERVER")
    database = os.getenv("TMS_DATABASE")
    driver = os.getenv("TMS_DRIVER", "ODBC Driver 18 for SQL Server")
    if not server or not database:
        raise DatabaseConfigurationError("Set TMS_SQLSERVER and TMS_DATABASE before execution.")
    username = os.getenv("TMS_SQL_USERNAME")
    password = os.getenv("TMS_SQL_PASSWORD")
    authentication = f"UID={username};PWD={password};" if username and password else "Trusted_Connection=yes;"
    trust = os.getenv("TMS_TRUST_SERVER_CERTIFICATE", "no")
    return f"DRIVER={{{driver}}};SERVER={server};DATABASE={database};Encrypt=yes;TrustServerCertificate={trust};{authentication}"


@contextmanager
def transaction():
    """Open a transaction and ensure rollback on any operation error."""
    try:
        import pyodbc
    except ImportError as exc:
        raise DatabaseConfigurationError("Install pyodbc to execute SQL Server operations.") from exc
    connection = pyodbc.connect(connection_string(), autocommit=False, timeout=5)
    connection.timeout = 15
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()

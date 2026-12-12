"""Fully executable, parameterized SQL Server implementation for Assignment 5.

The existing service module calls ``Repository.execute``.  Instantiate this
class and pass it to any of the 13 service functions.
"""
from __future__ import annotations

from sqlserver_database import DatabaseConfigurationError, transaction


class DatabaseOperationError(RuntimeError):
    pass


class SqlServerRepository:
    def execute(self, operation: str, payload: dict) -> dict:
        handler = getattr(self, "_" + operation, None)
        if handler is None:
            raise DatabaseOperationError("unsupported operation: " + operation)
        try:
            with transaction() as conn:
                return handler(conn, payload)
        except DatabaseConfigurationError:
            raise
        except Exception as exc:
            raise DatabaseOperationError(f"{operation} failed: {exc}") from exc

    @staticmethod
    def _timestamp_id(conn, stamp: dict) -> int:
        cur = conn.cursor()
        cur.execute("INSERT INTO structured_timestamp ([year],[month],[day],[hour],[minute]) OUTPUT inserted.ts_id VALUES (?,?,?,?,?)", stamp["year"], stamp["month"], stamp["day"], stamp.get("hour", 0), stamp.get("minute", 0))
        return cur.fetchone()[0]

    def _store_artifact(self, c, p):
        c.cursor().execute("INSERT INTO artifact (artifact_id,name,location_uri,description,artifact_type_id) VALUES (?,?,?,?,?)", p["artifact_id"], p["name"], p["location_uri"], p.get("description"), p["artifact_type_id"])
        return {"artifact_id": p["artifact_id"], "created": True}

    def _record_artifact_version(self, c, p):
        ts = self._timestamp_id(c, p["timestamp"])
        c.cursor().execute("INSERT INTO artifact_version (version_id,artifact_id,change_comment,ts_created_at,created_by_stakeholder_id) VALUES (?,?,?,?,?)", p["version_id"], p["artifact_id"], p.get("change_comment"), ts, p["created_by_stakeholder_id"])
        return {"version_id": p["version_id"], "timestamp_id": ts, "created": True}

    def _create_trace_link(self, c, p):
        c.cursor().execute("INSERT INTO traceability_link (link_id,source_artifact_id,target_artifact_id,link_kind_id,trace_status_id) VALUES (?,?,?,?,?)", p["link_id"], p["source_artifact_id"], p["target_artifact_id"], p["link_kind_id"], p["trace_status_id"])
        return {"link_id": p["link_id"], "created": True}

    def _validate_trace_link(self, c, p):
        cur=c.cursor(); cur.execute("SELECT COUNT(*) FROM rule_allowed_link_kind_junction k JOIN trace_rule_artifacttype_junction s ON s.rule_id=k.rule_id JOIN trace_rule_artifacttype_junction t ON t.rule_id=k.rule_id JOIN artifact sa ON sa.artifact_id=? JOIN artifact ta ON ta.artifact_id=? WHERE k.rule_id=? AND k.link_kind_id=? AND s.artifact_type_id=sa.artifact_type_id AND t.artifact_type_id=ta.artifact_type_id", p["source_artifact_id"], p["target_artifact_id"], p["rule_id"], p["link_kind_id"])
        return {"rule_id": p["rule_id"], "valid": cur.fetchone()[0] > 0}

    def _store_trace_evidence(self, c, p):
        ts=self._timestamp_id(c,p["timestamp"])
        c.cursor().execute("INSERT INTO trace_evidence (evidence_id,trace_link_id,rationale,notes,ts_recorded_at,created_by_stakeholder_id) VALUES (?,?,?,?,?,?)", p["evidence_id"],p["trace_link_id"],p.get("rationale"),p.get("notes"),ts,p["created_by_stakeholder_id"])
        return {"evidence_id":p["evidence_id"],"timestamp_id":ts,"created":True}

    def _assign_stakeholder_to_requirement(self,c,p):
        c.cursor().execute("INSERT INTO req_stakeholder_junction (req_artifact_id,stakeholder_id) VALUES (?,?)",p["req_artifact_id"],p["stakeholder_id"])
        return {"assigned":True,"req_artifact_id":p["req_artifact_id"],"stakeholder_id":p["stakeholder_id"]}

    def _maintain_traceability_rule(self,c,p):
        cur=c.cursor(); cur.execute("MERGE traceability_rule AS t USING (SELECT ? AS rule_id, ? AS rule_description) AS s ON t.rule_id=s.rule_id WHEN MATCHED THEN UPDATE SET rule_description=s.rule_description WHEN NOT MATCHED THEN INSERT (rule_id,rule_description) VALUES (s.rule_id,s.rule_description);",p["rule_id"],p.get("rule_description"))
        cur.execute("DELETE FROM rule_allowed_link_kind_junction WHERE rule_id=?; DELETE FROM trace_rule_artifacttype_junction WHERE rule_id=?;",p["rule_id"],p["rule_id"])
        for v in p["allowed_link_kind_ids"]: cur.execute("INSERT INTO rule_allowed_link_kind_junction (rule_id,link_kind_id) VALUES (?,?)",p["rule_id"],v)
        for v in p["allowed_artifact_type_ids"]: cur.execute("INSERT INTO trace_rule_artifacttype_junction (rule_id,artifact_type_id) VALUES (?,?)",p["rule_id"],v)
        return {"rule_id":p["rule_id"],"updated":True}

    def _get_artifacts_by_type(self,c,p):
        cur=c.cursor();cur.execute("SELECT artifact_id,name,location_uri,description,artifact_type_id FROM artifact WHERE artifact_type_id=? ORDER BY artifact_id",p["artifact_type_id"]); cols=[x[0] for x in cur.description]
        return {"artifacts":[dict(zip(cols,row)) for row in cur.fetchall()]}

    def _update_artifact_description(self,c,p):
        cur=c.cursor();cur.execute("UPDATE artifact SET description=? WHERE artifact_id=?",p["description"],p["artifact_id"])
        if cur.rowcount != 1: raise DatabaseOperationError("artifact not found")
        return {"artifact_id":p["artifact_id"],"updated":True}

    def _generate_traceability_report(self,c,p):
        cur=c.cursor();cur.execute("SELECT l.link_id,sa.artifact_id AS source_id,ta.artifact_id AS target_id,k.kind_name,s.status_name,e.evidence_id,e.rationale FROM traceability_link l JOIN artifact sa ON sa.artifact_id=l.source_artifact_id JOIN artifact ta ON ta.artifact_id=l.target_artifact_id JOIN trace_link_kind k ON k.link_kind_id=l.link_kind_id JOIN trace_status s ON s.trace_status_id=l.trace_status_id LEFT JOIN trace_evidence e ON e.trace_link_id=l.link_id ORDER BY l.link_id");cols=[x[0] for x in cur.description]
        return {"rows":[dict(zip(cols,row)) for row in cur.fetchall()]}

    def _build_graphical_trace(self,c,p):
        cur=c.cursor();cur.execute("SELECT artifact_id,name FROM artifact ORDER BY artifact_id"); nodes=[{"id":x[0],"label":x[1]} for x in cur.fetchall()]
        cur.execute("SELECT link_id,source_artifact_id,target_artifact_id,link_kind_id,trace_status_id FROM traceability_link ORDER BY link_id"); edges=[{"id":x[0],"source":x[1],"target":x[2],"link_kind_id":x[3],"trace_status_id":x[4]} for x in cur.fetchall()]
        return {"nodes":nodes,"edges":edges}

    def _store_stakeholder(self,c,p):
        c.cursor().execute("MERGE stakeholder AS t USING (SELECT ? AS stakeholder_id) AS s ON t.stakeholder_id=s.stakeholder_id WHEN MATCHED THEN UPDATE SET name=?,title=?,role=?,affiliation=?,contact_id=? WHEN NOT MATCHED THEN INSERT (stakeholder_id,name,title,role,affiliation,contact_id) VALUES (?,?,?,?,?,?);",p["stakeholder_id"],p["name"],p.get("title"),p.get("role"),p.get("affiliation"),p.get("contact_id"),p["stakeholder_id"],p["name"],p.get("title"),p.get("role"),p.get("affiliation"),p.get("contact_id"))
        return {"stakeholder_id":p["stakeholder_id"],"upserted":True}

    def _store_artifact_subtype(self,c,p):
        mapping={"requirement":("artifact_requirement",["priority"]),"model":("artifact_model",["modeling_tool"]),"code":("artifact_code",["language"]),"test":("artifact_test",["test_type"]),"hardware":("artifact_hardware",["name","part_number"]),"document":("artifact_document",["file_format"])}
        subtype=p["subtype"].lower()
        if subtype not in mapping: raise DatabaseOperationError("unsupported subtype")
        table,fields=mapping[subtype];values=[p["artifact_id"]]+[p.get(f) for f in fields]; columns=", ".join(["artifact_id"]+fields); markers=", ".join("?" for _ in values)
        c.cursor().execute(f"INSERT INTO {table} ({columns}) VALUES ({markers})",*values)
        return {"artifact_id":p["artifact_id"],"subtype":subtype,"created":True}

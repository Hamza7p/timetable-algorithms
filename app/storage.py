"""أرشفة المسائل وعمليات التشغيل في SQLite (مكتمل)."""
import json
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "archive.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS problems(
  id INTEGER PRIMARY KEY, name TEXT NOT NULL, data TEXT NOT NULL, updated TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS runs(
  id INTEGER PRIMARY KEY, name TEXT NOT NULL, data TEXT NOT NULL,
  result TEXT NOT NULL, created TEXT NOT NULL);
"""


def _db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def list_items(table):
    assert table in ("problems", "runs")
    with closing(_db()) as con:
        rows = con.execute(f"SELECT * FROM {table} ORDER BY id DESC").fetchall()
    out = []
    for r in rows:
        item = dict(r)
        item["data"] = json.loads(item["data"])
        if "result" in item:
            item["result"] = json.loads(item["result"])
        out.append(item)
    return out


def save_problem(name, data, problem_id=None):
    with closing(_db()) as con, con:
        payload = json.dumps(data, ensure_ascii=False)
        if problem_id:
            cur = con.execute("UPDATE problems SET name=?, data=?, updated=? WHERE id=?",
                              (name, payload, _now(), problem_id))
            if cur.rowcount:
                return problem_id
        return con.execute("INSERT INTO problems(name,data,updated) VALUES(?,?,?)",
                           (name, payload, _now())).lastrowid


def save_run(name, data, result):
    with closing(_db()) as con, con:
        return con.execute("INSERT INTO runs(name,data,result,created) VALUES(?,?,?,?)",
                           (name, json.dumps(data, ensure_ascii=False),
                            json.dumps(result, ensure_ascii=False), _now())).lastrowid


def delete(table, item_id):
    assert table in ("problems", "runs")
    with closing(_db()) as con, con:
        con.execute(f"DELETE FROM {table} WHERE id=?", (item_id,))

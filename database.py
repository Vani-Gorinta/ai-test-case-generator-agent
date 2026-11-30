import json
import sqlite3
from pathlib import Path
from datetime import datetime, timezone
from contextlib import contextmanager

DB_PATH = Path(__file__).resolve().parent / "data" / "testpilot.db"


@contextmanager
def _connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    with _connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                requirement TEXT NOT NULL,
                analysis_json TEXT NOT NULL,
                model_name TEXT,
                created_at TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS test_cases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id INTEGER NOT NULL,
                case_id TEXT NOT NULL,
                category TEXT NOT NULL,
                title TEXT NOT NULL,
                preconditions TEXT NOT NULL,
                steps_json TEXT NOT NULL,
                test_data TEXT NOT NULL,
                expected_result TEXT NOT NULL,
                priority TEXT NOT NULL,
                FOREIGN KEY(run_id) REFERENCES runs(id) ON DELETE CASCADE
            )
        """)


def save_run(requirement, analysis, test_cases, model_name=""):
    created_at = datetime.now(timezone.utc).astimezone().isoformat(
        timespec="seconds"
    )

    with _connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO runs(
                requirement, analysis_json, model_name, created_at
            ) VALUES (?, ?, ?, ?)
            """,
            (
                requirement,
                json.dumps(analysis, ensure_ascii=False),
                model_name,
                created_at
            )
        )

        run_id = cursor.lastrowid

        for case in test_cases:
            conn.execute("""
                INSERT INTO test_cases(
                    run_id, case_id, category, title, preconditions,
                    steps_json, test_data, expected_result, priority
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                run_id,
                case["id"],
                case["category"],
                case["title"],
                case["preconditions"],
                json.dumps(case["steps"], ensure_ascii=False),
                case["test_data"],
                case["expected_result"],
                case["priority"]
            ))

        return run_id


def list_runs():
    with _connect() as conn:
        rows = conn.execute("""
            SELECT r.id, r.requirement, r.created_at, r.model_name,
                   COUNT(t.id) AS case_count
            FROM runs r
            LEFT JOIN test_cases t ON t.run_id = r.id
            GROUP BY r.id
            ORDER BY r.id DESC
        """).fetchall()

        return [dict(row) for row in rows]


def get_run(run_id):
    with _connect() as conn:
        run = conn.execute(
            "SELECT * FROM runs WHERE id = ?",
            (run_id,)
        ).fetchone()

        if run is None:
            return None

        rows = conn.execute(
            "SELECT * FROM test_cases WHERE run_id = ? ORDER BY id",
            (run_id,)
        ).fetchall()

        cases = []

        for row in rows:
            cases.append({
                "id": row["case_id"],
                "category": row["category"],
                "title": row["title"],
                "preconditions": row["preconditions"],
                "steps": json.loads(row["steps_json"]),
                "test_data": row["test_data"],
                "expected_result": row["expected_result"],
                "priority": row["priority"]
            })

        return {
            "id": run["id"],
            "requirement": run["requirement"],
            "analysis": json.loads(run["analysis_json"]),
            "model_name": run["model_name"],
            "created_at": run["created_at"],
            "test_cases": cases
        }


def update_test_case(run_id, case):
    with _connect() as conn:
        conn.execute("""
            UPDATE test_cases
            SET category=?, title=?, preconditions=?, steps_json=?,
                test_data=?, expected_result=?, priority=?
            WHERE run_id=? AND case_id=?
        """, (
            case["category"],
            case["title"],
            case["preconditions"],
            json.dumps(case["steps"], ensure_ascii=False),
            case["test_data"],
            case["expected_result"],
            case["priority"],
            run_id,
            case["id"]
        ))


def delete_test_case(run_id, case_id):
    with _connect() as conn:
        conn.execute(
            "DELETE FROM test_cases WHERE run_id=? AND case_id=?",
            (run_id, case_id)
        )


def delete_run(run_id):
    with _connect() as conn:
        conn.execute(
            "DELETE FROM runs WHERE id=?",
            (run_id,)
        )
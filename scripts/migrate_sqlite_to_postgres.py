"""Copy a read-only SQLite snapshot into an EMPTY PostgreSQL database.

Run before switching Render's DATABASE_URL; never commits credentials or dumps.
Usage: TARGET_DATABASE_URL=<secret> python scripts/migrate_sqlite_to_postgres.py /path/backup.db
Source is never modified. Nonempty destinations are refused, not overwritten.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import sqlite3
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

TABLES = ("teachers", "accounts", "materials", "analyses", "programs", "program_weeks", "account_sessions", "account_throttle", "lesson_chat_messages")


def read_snapshot(source: Path) -> dict:
    if not source.is_file():
        raise ValueError("SQLite snapshot file not found.")
    connection = sqlite3.connect(source.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        connection.execute("BEGIN")
        if connection.execute("PRAGMA quick_check").fetchone()[0] != "ok":
            raise ValueError("SQLite integrity check failed.")
        if connection.execute("PRAGMA foreign_key_check").fetchone() is not None:
            raise ValueError("SQLite contains broken references; migration stopped.")
        existing = {row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        snapshot = {}
        for table in TABLES:
            if table not in existing:
                snapshot[table] = {"columns": [], "rows": []}
                continue
            cursor = connection.execute(f'SELECT * FROM "{table}"')
            snapshot[table] = {"columns": [column[0] for column in cursor.description], "rows": cursor.fetchall()}
        return snapshot
    finally:
        connection.close()


def migrate(source: Path, destination: str) -> dict[str, int]:
    if not destination.startswith(("postgres://", "postgresql://")):
        raise ValueError("TARGET_DATABASE_URL must be a PostgreSQL URL.")
    snapshot = read_snapshot(source)
    import psycopg
    from psycopg import sql
    from app import db

    # Schema creation and copying share ONE transaction. Any failure rolls back.
    with psycopg.connect(destination, connect_timeout=15) as connection:
        connection.execute("SELECT pg_advisory_xact_lock(824743012)")
        for statement in db._statements(db._postgres_schema()):
            connection.execute(statement)
        connection.execute("""CREATE TABLE IF NOT EXISTS accounts (
            id SERIAL PRIMARY KEY, teacher_id INTEGER NOT NULL UNIQUE REFERENCES teachers(id),
            username TEXT NOT NULL UNIQUE, email TEXT NOT NULL UNIQUE,
            display_name TEXT NOT NULL, password_hash TEXT NOT NULL, created_at TEXT NOT NULL,
            teaching_context TEXT, experience_years TEXT, primary_subject TEXT, growth_goal TEXT,
            show_in_leaderboard INTEGER NOT NULL DEFAULT 1)""")
        connection.execute("""CREATE TABLE IF NOT EXISTS account_sessions (
            token_hash TEXT PRIMARY KEY, account_id INTEGER NOT NULL REFERENCES accounts(id),
            expires_at BIGINT NOT NULL, created_at TEXT NOT NULL)""")
        connection.execute("CREATE INDEX IF NOT EXISTS idx_sessions_account ON account_sessions(account_id)")
        connection.execute("""CREATE TABLE IF NOT EXISTS account_throttle (
            throttle_key TEXT PRIMARY KEY, attempts INTEGER NOT NULL, expires_at BIGINT NOT NULL)""")
        connection.execute(sql.SQL("LOCK TABLE {} IN ACCESS EXCLUSIVE MODE").format(
            sql.SQL(", ").join(sql.Identifier(table) for table in TABLES)))
        for table in TABLES:
            connection.execute(sql.SQL("ALTER TABLE {} ENABLE ROW LEVEL SECURITY").format(sql.Identifier(table)))
            count = connection.execute(sql.SQL("SELECT COUNT(*) FROM {}").format(sql.Identifier(table))).fetchone()[0]
            if count:
                raise ValueError(f"Destination table {table} is not empty; nothing was copied.")
        for table, data in snapshot.items():
            if data["rows"]:
                query = sql.SQL("INSERT INTO {} ({}) VALUES ({})").format(sql.Identifier(table),
                    sql.SQL(", ").join(map(sql.Identifier, data["columns"])),
                    sql.SQL(", ").join(sql.Placeholder() for _ in data["columns"]))
                with connection.cursor() as cursor:
                    cursor.executemany(query, data["rows"])
            if "id" in data["columns"]:
                connection.execute(sql.SQL("SELECT setval(pg_get_serial_sequence(%s,'id'), COALESCE(MAX(id),1), COUNT(*)>0) FROM {}").format(sql.Identifier(table)), (table,))
            # Verify complete row values, including password/session hashes, before commit.
            if data["columns"]:
                actual = connection.execute(sql.SQL("SELECT {} FROM {}").format(
                    sql.SQL(", ").join(map(sql.Identifier, data["columns"])), sql.Identifier(table))).fetchall()
                if sorted(actual, key=repr) != sorted(data["rows"], key=repr):
                    raise ValueError(f"Verification failed for {table}; transaction rolled back.")
    return {table: len(data["rows"]) for table, data in snapshot.items()}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--check", action="store_true", help="Check source integrity and counts without connecting to PostgreSQL")
    args = parser.parse_args()
    try:
        if args.check:
            result = {table: len(data["rows"]) for table, data in read_snapshot(args.source).items()}
        else:
            result = migrate(args.source, os.environ.get("TARGET_DATABASE_URL", ""))
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    except Exception:
        # Database errors may contain credentials and private data. Never echo them.
        print("Migration failed; destination changes were rolled back. Check connectivity and schema privately.", file=sys.stderr)
        return 1
    for table, count in result.items():
        print(f"{table}: {count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

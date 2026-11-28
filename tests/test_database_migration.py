"""Read-only migration snapshot tests; no real PostgreSQL credentials needed."""
import hashlib
from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest

from scripts.migrate_sqlite_to_postgres import migrate, read_snapshot


class SnapshotTests(unittest.TestCase):
    def test_reads_legacy_database_without_modifying_source(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "legacy.db"
            with closing(sqlite3.connect(source)) as connection:
                connection.execute("CREATE TABLE teachers(id INTEGER PRIMARY KEY,name TEXT,created_at TEXT)")
                connection.execute("INSERT INTO teachers VALUES(1,'Аида','2026-11-28')")
                connection.commit()
            before = hashlib.sha256(source.read_bytes()).digest()
            snapshot = read_snapshot(source)
            self.assertEqual(snapshot["teachers"]["rows"], [(1, "Аида", "2026-11-28")])
            self.assertEqual(snapshot["accounts"]["rows"], [])
            self.assertEqual(before, hashlib.sha256(source.read_bytes()).digest())

    def test_missing_snapshot_never_creates_an_empty_source(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "absent.db"
            with self.assertRaises(ValueError):
                read_snapshot(source)
            self.assertFalse(source.exists())

    def test_broken_foreign_keys_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "broken.db"
            with closing(sqlite3.connect(source)) as connection:
                connection.executescript("CREATE TABLE teachers(id INTEGER PRIMARY KEY); CREATE TABLE materials(id INTEGER PRIMARY KEY, teacher_id INTEGER REFERENCES teachers(id)); INSERT INTO materials VALUES(1,999);")
            with self.assertRaisesRegex(ValueError, "broken references"):
                read_snapshot(source)

    def test_non_postgres_destination_rejected_before_any_write(self):
        with self.assertRaisesRegex(ValueError, "PostgreSQL"):
            migrate(Path("unused.db"), "sqlite:///unsafe.db")


if __name__ == "__main__":
    unittest.main()

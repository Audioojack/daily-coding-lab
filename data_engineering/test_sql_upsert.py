"""AI-assisted exercise: idempotent SQLite ingestion of versioned records.

Run: python data_engineering/test_sql_upsert.py
A primary key prevents duplicates; the WHERE clause rejects stale updates.
Equal versions keep the first value. Callers own transaction boundaries.
"""
import sqlite3
import unittest


SQL = """
INSERT INTO events (event_id, version, payload) VALUES (?, ?, ?)
ON CONFLICT(event_id) DO UPDATE SET
    version = excluded.version, payload = excluded.payload
WHERE excluded.version > events.version
"""


def ingest(connection, records):
    """Apply an iterable of (event_id, version, payload) tuples."""
    connection.executemany(SQL, records)


class TestVersionedIngestion(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        self.db.execute('CREATE TABLE events (event_id TEXT PRIMARY KEY NOT NULL, '
                        'version INTEGER NOT NULL, payload TEXT NOT NULL)')

    def rows(self):
        return self.db.execute('SELECT * FROM events ORDER BY event_id').fetchall()

    def test_replay(self):
        batch = [('a', 1, 'original'), ('b', 1, 'other')]
        ingest(self.db, batch)
        ingest(self.db, batch)
        self.assertEqual(self.rows(), batch)

    def test_newer_and_stale(self):
        ingest(self.db, [('a', 1, 'old'), ('a', 3, 'new'), ('a', 2, 'stale')])
        self.assertEqual(self.rows(), [('a', 3, 'new')])

    def test_equal_version(self):
        ingest(self.db, [('a', 1, 'first'), ('a', 1, 'second')])
        self.assertEqual(self.rows(), [('a', 1, 'first')])

    def test_generator_and_empty(self):
        ingest(self.db, iter([('a', 1, "it's data")]))
        ingest(self.db, [])
        self.assertEqual(self.rows(), [('a', 1, "it's data")])

    def test_rollback(self):
        with self.assertRaises(sqlite3.IntegrityError):
            with self.db:
                ingest(self.db, [('a', 1, 'valid'), ('b', 1, None)])
        self.assertEqual(self.rows(), [])


if __name__ == '__main__':
    unittest.main()

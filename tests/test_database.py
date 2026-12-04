import unittest
import tempfile
from pathlib import Path
from taskflow.database import TaskDatabase

class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = TaskDatabase(Path(self.temp.name) / "test.db")

    def tearDown(self):
        self.temp.cleanup()

    def test_create_and_read(self):
        self.db.add("Read course brief", "Part 1", "High", "2026-12-10")
        rows = self.db.all()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["title"], "Read course brief")

    def test_update_delete_complete(self):
        self.db.add("Test task", "", "Low", "")
        task_id = self.db.all()[0]["id"]
        self.db.update(task_id, "Updated", "details", "High", "")
        self.db.set_completed(task_id, True)
        self.assertEqual(self.db.all()[0]["completed"], 1)
        self.db.delete(task_id)
        self.assertEqual(len(self.db.all()), 0)

if __name__ == "__main__":
    unittest.main()

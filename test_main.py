import csv
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import main


class TestTaskCLI(unittest.TestCase):
    def setUp(self):
        main.DATA_FILE = Path("test_tasks.json")
        if main.DATA_FILE.exists():
            main.DATA_FILE.unlink()

    def tearDown(self):
        if main.DATA_FILE.exists():
            main.DATA_FILE.unlink()

    def test_add_and_load(self):
        main.add_task("Setup CI pipeline")
        tasks = main.load_tasks()
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]["title"], "Setup CI pipeline")
        self.assertEqual(tasks[0]["status"], "open")


class TestExport(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "tasks.json"
        data_file = patch.object(main, "DATA_FILE", self.path)
        data_file.start()
        self.addCleanup(data_file.stop)

    def export(self, fmt):
        output = StringIO()
        with patch("sys.argv", ["devflow", "export", "--format", fmt]):
            with redirect_stdout(output):
                main.main()
        return output.getvalue()

    def test_csv_preserves_titles_and_order(self):
        title = 'Review "Café", notes\nPart 2'
        main.save_tasks([
            {"id": 3, "title": title, "status": "done", "created_at": "2026-01-03"},
            {"id": 1, "title": "Plan", "status": "open", "created_at": "2026-01-01"},
        ])
        before = self.path.read_bytes()
        rows = list(csv.reader(StringIO(self.export("csv"))))
        self.assertEqual(rows, [
            ["id", "title", "status", "created_at"],
            ["3", title, "done", "2026-01-03"],
            ["1", "Plan", "open", "2026-01-01"],
        ])
        self.assertEqual(self.path.read_bytes(), before)

    def test_markdown_keeps_title_in_one_cell(self):
        main.save_tasks([{
            "id": 1, "title": "R&D | *draft* \\ notes\r\n<review>",
            "status": "open", "created_at": "2026-01-01",
        }])
        before = self.path.read_bytes()
        self.assertEqual(self.export("markdown").splitlines(), [
            "| id | title | status | created_at |",
            "| --- | --- | --- | --- |",
            r"| 1 | R&amp;D \| \*draft\* \\ notes<br>&lt;review&gt; | open | 2026-01-01 |",
        ])
        self.assertEqual(self.path.read_bytes(), before)

    def test_missing_file_exports_only_headers_without_creating_it(self):
        self.assertEqual(list(csv.reader(StringIO(self.export("csv")))), [
            ["id", "title", "status", "created_at"],
        ])
        self.assertEqual(self.export("markdown").splitlines(), [
            "| id | title | status | created_at |",
            "| --- | --- | --- | --- |",
        ])
        self.assertFalse(self.path.exists())


if __name__ == "__main__":
    unittest.main()

import unittest
from pathlib import Path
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


if __name__ == "__main__":
    unittest.main()

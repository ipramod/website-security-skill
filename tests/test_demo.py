"""Exercise the public demo command with no project or third-party packages."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class Demo(unittest.TestCase):
    def test_temporary_project_and_output(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            command = [sys.executable, "-I", "-S", str(ROOT / "examples/demo.py")]
            result = subprocess.run(command, cwd=folder, capture_output=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            output = folder / "security-demo.html"
            self.assertEqual(list(folder.iterdir()), [output])
            page = output.read_text(encoding="utf-8")
            self.assertIn("Current flags (1)", page)
            self.assertIn("COOKIE-TLS", page)
            self.assertIn("DEBUG / settings/production.py", page)
            self.assertIn("HOSTS / settings/production.py", page)
            self.assertIn("Django", page)
            self.assertNotIn("bakery.example", page)
            result = subprocess.run(command, cwd=folder, capture_output=True, timeout=30)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(output.read_text(encoding="utf-8"), page)

from __future__ import annotations

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from job_application_agent.cli import main


class CliTests(unittest.TestCase):
    def test_init_creates_safe_workspace(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary) / "workspace"
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                exit_code = main(["init", str(workspace)])
            self.assertEqual(exit_code, 0)
            self.assertTrue((workspace / "profile" / "resume_fact_bank.md").exists())
            self.assertTrue((workspace / "applications" / "application_tracker.csv").exists())

    def test_score_json(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            description = Path(temporary) / "job.md"
            description.write_text("SQL Python Snowflake analytics stakeholder", encoding="utf-8")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                exit_code = main(["score", str(description), "--json"])
            self.assertEqual(exit_code, 0)
            self.assertIn('"fit_score"', output.getvalue())


if __name__ == "__main__":
    unittest.main()


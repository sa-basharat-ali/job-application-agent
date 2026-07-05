from __future__ import annotations

import csv
import tempfile
import unittest
from pathlib import Path

from job_application_agent.core import (
    TRACKER_COLUMNS,
    append_tracker,
    canonical_url,
    create_job_folder,
    find_duplicate,
    fit_category,
    initialize_workspace,
    load_tracker,
    score_text,
    slugify,
    validate_workspace,
)


class CoreTests(unittest.TestCase):
    def test_slugify(self) -> None:
        self.assertEqual(slugify("Example, Inc."), "Example_Inc")
        self.assertEqual(slugify("Data / Analytics Engineer"), "Data_Analytics_Engineer")

    def test_canonical_url_removes_tracking(self) -> None:
        self.assertEqual(
            canonical_url("HTTPS://Example.com/jobs/123/?utm_source=test#apply"),
            "https://example.com/jobs/123",
        )

    def test_score_categories(self) -> None:
        result = score_text("SQL Python dbt Airflow Snowflake analytics data modeling dashboard stakeholder")
        self.assertGreaterEqual(result.score, 80)
        self.assertIn(result.category, {"good", "strong"})
        self.assertEqual(fit_category(85), "strong")
        self.assertEqual(fit_category(70), "good")
        self.assertEqual(fit_category(55), "stretch")
        self.assertEqual(fit_category(54), "low_fit")

    def test_risk_terms_reduce_score(self) -> None:
        baseline = score_text("SQL Python analytics")
        risky = score_text("SQL Python analytics active security clearance")
        self.assertLess(risky.score, baseline.score)
        self.assertIn("active security clearance", risky.risks)

    def test_tracker_and_duplicate_detection(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            tracker = Path(temporary) / "application_tracker.csv"
            append_tracker(
                tracker,
                {
                    "company": "Example Co",
                    "role": "Analytics Engineer",
                    "job_url": "https://example.com/jobs/1?source=feed",
                    "application_status": "reviewed",
                },
            )
            rows = load_tracker(tracker)
            self.assertEqual(list(rows[0]), TRACKER_COLUMNS)
            duplicate = find_duplicate(rows, "Other", "Other", "https://example.com/jobs/1")
            self.assertIsNotNone(duplicate)

    def test_create_job_folder_refuses_duplicate(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            tracker = workspace / "applications" / "application_tracker.csv"
            append_tracker(
                tracker,
                {
                    "company": "Example Co",
                    "role": "Data Analyst",
                    "job_url": "https://example.com/jobs/2",
                    "application_status": "reviewed",
                },
            )
            with self.assertRaises(ValueError):
                create_job_folder(workspace, "Example Co", "Data Analyst", "https://example.com/jobs/2")

    def test_initialize_and_validate_workspace(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            template_root = root / "templates"
            (template_root / "profile").mkdir(parents=True)
            for filename in (
                "resume_fact_bank.md",
                "career_profile.md",
                "application_answers.md",
                "job_preferences.md",
            ):
                (template_root / "profile" / filename).write_text("# Template\n", encoding="utf-8")
            (template_root / "applications").mkdir()
            with (template_root / "applications" / "application_tracker.csv").open(
                "w", newline="", encoding="utf-8"
            ) as handle:
                csv.writer(handle).writerow(TRACKER_COLUMNS)

            workspace = root / "workspace"
            initialize_workspace(workspace, template_root)
            errors = validate_workspace(workspace)
            self.assertEqual(len(errors), 2)
            master = workspace / "resumes" / "master"
            (master / "master_resume_template.docx").write_bytes(b"docx")
            (master / "master_resume_reference.pdf").write_bytes(b"pdf")
            self.assertEqual(validate_workspace(workspace), [])


if __name__ == "__main__":
    unittest.main()


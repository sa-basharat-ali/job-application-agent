from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from job_application_agent.privacy import scan


class PrivacyTests(unittest.TestCase):
    def test_detects_common_personal_data(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "unsafe.md").write_text(
                "Contact jane@example.org or call 212-555-0199.\n",  # privacy-allow
                encoding="utf-8",
            )
            findings = scan(root)
            self.assertEqual({finding.kind for finding in findings}, {"email address", "US phone number"})

    def test_placeholder_templates_pass(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "safe.md").write_text("Email: [EMAIL]\nPhone: [PHONE]\n", encoding="utf-8")
            self.assertEqual(scan(root), [])

    def test_allow_marker_skips_documentation_example(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "docs.md").write_text(
                "Example: jane@example.org  # privacy-allow\n",  # privacy-allow
                encoding="utf-8",
            )
            self.assertEqual(scan(root), [])


if __name__ == "__main__":
    unittest.main()


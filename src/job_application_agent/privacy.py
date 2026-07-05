from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path


TEXT_SUFFIXES = {".md", ".txt", ".csv", ".json", ".toml", ".yaml", ".yml", ".py"}
SENSITIVE_PATTERNS = {
    "email address": re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE),
    "US phone number": re.compile(r"(?<!\d)(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}(?!\d)"),
    "US SSN-like value": re.compile(r"(?<!\d)\d{3}-\d{2}-\d{4}(?!\d)"),
}


@dataclass(frozen=True)
class Finding:
    path: Path
    line: int
    kind: str


def scan(root: Path, ignored_parts: set[str] | None = None) -> list[Finding]:
    ignored = ignored_parts or {".git", ".venv", "dist", "build", "__pycache__"}
    findings: list[Finding] = []
    for path in root.rglob("*"):
        if not path.is_file() or any(part in ignored for part in path.parts):
            continue
        if path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for line_number, line in enumerate(text.splitlines(), start=1):
            if "privacy-allow" in line:
                continue
            for kind, pattern in SENSITIVE_PATTERNS.items():
                if pattern.search(line):
                    findings.append(Finding(path, line_number, kind))
    return findings


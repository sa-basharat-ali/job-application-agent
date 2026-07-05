from __future__ import annotations

import csv
import re
import shutil
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit


TRACKER_COLUMNS = [
    "date_found",
    "company",
    "role",
    "location",
    "work_arrangement",
    "employment_type",
    "salary",
    "job_url",
    "source",
    "date_posted",
    "fit_score",
    "fit_category",
    "key_matching_requirements",
    "missing_requirements",
    "base_resume_used",
    "tailored_resume_file",
    "cover_letter_file",
    "application_status",
    "submission_date",
    "follow_up_date",
    "custom_questions",
    "notes",
]

REQUIRED_PROFILE_FILES = [
    "resume_fact_bank.md",
    "career_profile.md",
    "application_answers.md",
    "job_preferences.md",
]

DEFAULT_POSITIVE_TERMS = [
    "sql",
    "python",
    "dbt",
    "airflow",
    "snowflake",
    "tableau",
    "power bi",
    "data modeling",
    "analytics",
    "stakeholder",
    "dashboard",
    "forecasting",
]

DEFAULT_RISK_TERMS = [
    "active security clearance",
    "no visa sponsorship",
    "cannot sponsor",
    "staff engineer",
    "principal engineer",
    "engineering manager",
]


@dataclass(frozen=True)
class ScoreResult:
    score: int
    category: str
    matches: tuple[str, ...]
    risks: tuple[str, ...]


def slugify(value: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9]+", "_", value.strip())
    return cleaned.strip("_") or "Unknown"


def canonical_url(url: str) -> str:
    parts = urlsplit(url.strip())
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), parts.path.rstrip("/"), "", ""))


def fit_category(score: int) -> str:
    if score >= 85:
        return "strong"
    if score >= 70:
        return "good"
    if score >= 55:
        return "stretch"
    return "low_fit"


def score_text(
    text: str,
    positive_terms: list[str] | None = None,
    risk_terms: list[str] | None = None,
) -> ScoreResult:
    lowered = text.lower()
    positives = positive_terms or DEFAULT_POSITIVE_TERMS
    risks_to_check = risk_terms or DEFAULT_RISK_TERMS
    matches = tuple(sorted({term for term in positives if term.lower() in lowered}))
    risks = tuple(sorted({term for term in risks_to_check if term.lower() in lowered}))
    score = max(0, min(100, 45 + 4 * len(matches) - 10 * len(risks)))
    return ScoreResult(score, fit_category(score), matches, risks)


def load_tracker(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def find_duplicate(rows: list[dict[str, str]], company: str, role: str, job_url: str) -> dict[str, str] | None:
    target_url = canonical_url(job_url)
    target_company = company.strip().casefold()
    target_role = role.strip().casefold()
    for row in rows:
        row_url = canonical_url(row.get("job_url", ""))
        same_url = bool(target_url) and row_url == target_url
        same_identity = (
            row.get("company", "").strip().casefold() == target_company
            and row.get("role", "").strip().casefold() == target_role
        )
        if same_url or same_identity:
            return row
    return None


def append_tracker(path: Path, values: dict[str, str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    exists = path.exists() and path.stat().st_size > 0
    row = {column: values.get(column, "") for column in TRACKER_COLUMNS}
    with path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=TRACKER_COLUMNS)
        if not exists:
            writer.writeheader()
        writer.writerow(row)


def create_job_folder(workspace: Path, company: str, role: str, job_url: str, run_date: str | None = None) -> Path:
    tracker = workspace / "applications" / "application_tracker.csv"
    duplicate = find_duplicate(load_tracker(tracker), company, role, job_url)
    if duplicate:
        raise ValueError(f"Duplicate job already tracked with status: {duplicate.get('application_status', 'unknown')}")
    day = run_date or date.today().isoformat()
    folder = workspace / "applications" / "by_job" / f"{day}_{slugify(company)}_{slugify(role)}"
    if folder.exists():
        raise FileExistsError(folder)
    folder.mkdir(parents=True)
    (folder / "job_description.md").write_text("# Job Description\n\n", encoding="utf-8")
    (folder / "original_post_snapshot.md").write_text("# Original Post Snapshot\n\n", encoding="utf-8")
    (folder / "application_summary.md").write_text(
        "# Application Summary\n\n"
        f"- company: {company}\n"
        f"- role: {role}\n"
        f"- job URL: {job_url}\n"
        "- fit score:\n- strengths:\n- weaker requirements:\n- generated files:\n"
        "- custom questions:\n- completed answers:\n- blockers:\n- current status: researching\n",
        encoding="utf-8",
    )
    return folder


def initialize_workspace(destination: Path, template_root: Path, force: bool = False) -> list[Path]:
    if destination.exists() and any(destination.iterdir()) and not force:
        raise FileExistsError(f"Destination is not empty: {destination}")
    destination.mkdir(parents=True, exist_ok=True)
    created: list[Path] = []
    for source in template_root.rglob("*"):
        if source.is_dir():
            continue
        relative = source.relative_to(template_root)
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists() and not force:
            continue
        shutil.copy2(source, target)
        created.append(target)
    (destination / "applications" / "by_job").mkdir(parents=True, exist_ok=True)
    (destination / "resumes" / "master").mkdir(parents=True, exist_ok=True)
    return created


def validate_workspace(workspace: Path) -> list[str]:
    errors: list[str] = []
    for filename in REQUIRED_PROFILE_FILES:
        path = workspace / "profile" / filename
        if not path.exists():
            errors.append(f"Missing profile file: {path}")
    tracker = workspace / "applications" / "application_tracker.csv"
    if not tracker.exists():
        errors.append(f"Missing tracker: {tracker}")
    else:
        with tracker.open(newline="", encoding="utf-8") as handle:
            header = next(csv.reader(handle), [])
        missing_columns = [column for column in TRACKER_COLUMNS if column not in header]
        if missing_columns:
            errors.append("Tracker is missing columns: " + ", ".join(missing_columns))
    master_docx = workspace / "resumes" / "master" / "master_resume_template.docx"
    master_pdf = workspace / "resumes" / "master" / "master_resume_reference.pdf"
    if not master_docx.exists():
        errors.append(f"Add your editable master resume: {master_docx}")
    if not master_pdf.exists():
        errors.append(f"Add your visual resume reference: {master_pdf}")
    return errors


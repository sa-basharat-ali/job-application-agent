from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

from .core import (
    append_tracker,
    create_job_folder,
    fit_category,
    find_duplicate,
    initialize_workspace,
    load_tracker,
    score_text,
    validate_workspace,
)
from .privacy import scan


def template_root() -> Path:
    return Path(__file__).resolve().parent / "templates"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="job-agent", description="Supervised job-application workspace tools")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init = subparsers.add_parser("init", help="Create a private workspace from safe templates")
    init.add_argument("destination", type=Path)
    init.add_argument("--force", action="store_true")

    validate = subparsers.add_parser("validate", help="Validate workspace structure and required assets")
    validate.add_argument("workspace", type=Path)

    score = subparsers.add_parser("score", help="Get a first-pass keyword fit score")
    score.add_argument("job_description", type=Path)
    score.add_argument("--json", action="store_true")

    new_job = subparsers.add_parser("new-job", help="Create a job folder after duplicate checking")
    new_job.add_argument("workspace", type=Path)
    new_job.add_argument("--company", required=True)
    new_job.add_argument("--role", required=True)
    new_job.add_argument("--url", required=True)
    new_job.add_argument("--date")

    log = subparsers.add_parser("log", help="Append a reviewed job to the tracker")
    log.add_argument("workspace", type=Path)
    log.add_argument("--company", required=True)
    log.add_argument("--role", required=True)
    log.add_argument("--url", required=True)
    log.add_argument("--status", default="reviewed")
    log.add_argument("--score", type=int)
    log.add_argument("--folder", default="")

    privacy = subparsers.add_parser("privacy-check", help="Scan text files for accidental personal data")
    privacy.add_argument("root", type=Path, nargs="?", default=Path.cwd())

    tracker = subparsers.add_parser("tracker", help="Print tracker rows as JSON")
    tracker.add_argument("workspace", type=Path)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "init":
        created = initialize_workspace(args.destination, template_root(), args.force)
        print(f"Created workspace at {args.destination} ({len(created)} template files).")
        print("Next: add master_resume_template.docx and master_resume_reference.pdf, then run validate.")
        return 0
    if args.command == "validate":
        errors = validate_workspace(args.workspace)
        if errors:
            print("Workspace needs attention:")
            for error in errors:
                print(f"- {error}")
            return 1
        print("Workspace is ready.")
        return 0
    if args.command == "score":
        result = score_text(args.job_description.read_text(encoding="utf-8", errors="ignore"))
        payload = {
            "fit_score": result.score,
            "fit_category": result.category,
            "matching_terms": result.matches,
            "risk_terms": result.risks,
        }
        if args.json:
            print(json.dumps(payload, indent=2))
        else:
            for key, value in payload.items():
                print(f"{key}: {', '.join(value) if isinstance(value, tuple) else value}")
        return 0
    if args.command == "new-job":
        try:
            folder = create_job_folder(args.workspace, args.company, args.role, args.url, args.date)
        except (FileExistsError, ValueError) as exc:
            print(str(exc), file=sys.stderr)
            return 1
        print(folder)
        return 0
    if args.command == "log":
        tracker_path = args.workspace / "applications" / "application_tracker.csv"
        duplicate = find_duplicate(load_tracker(tracker_path), args.company, args.role, args.url)
        if duplicate:
            print(
                "Duplicate job already tracked with status: "
                + duplicate.get("application_status", "unknown"),
                file=sys.stderr,
            )
            return 1
        append_tracker(
            tracker_path,
            {
                "date_found": date.today().isoformat(),
                "company": args.company,
                "role": args.role,
                "job_url": args.url,
                "application_status": args.status,
                "fit_score": "" if args.score is None else str(args.score),
                "fit_category": "" if args.score is None else fit_category(args.score),
                "notes": f"Folder: {args.folder}" if args.folder else "",
            },
        )
        print("Tracker updated.")
        return 0
    if args.command == "privacy-check":
        findings = scan(args.root)
        if findings:
            print("Potential personal data found:")
            for finding in findings:
                print(f"- {finding.path}:{finding.line}: {finding.kind}")
            return 1
        print("No obvious personal data found in text files.")
        return 0
    if args.command == "tracker":
        rows = load_tracker(args.workspace / "applications" / "application_tracker.csv")
        print(json.dumps(rows, indent=2))
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())

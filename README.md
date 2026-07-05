# Supervised Job Application Agent

A local-first workflow for finding, evaluating, tailoring, and preparing high-quality job applications with a human in control.

The project combines:

- A reusable Codex skill that defines the application workflow and hard safety stops.
- A dependency-free Python CLI for workspace setup, duplicate detection, fit triage, tracking, and privacy checks.
- Private workspace templates for verified facts, reusable answers, job preferences, application summaries, and review queues.
- A resume workflow that preserves an editable Word template and requires visual PDF review.

It prepares applications. It does **not** autonomously submit them.

## Why This Exists

Job-search automation often optimizes for application count. This project optimizes for truthful, well-matched applications while keeping sensitive decisions and final submission with the applicant.

Core principles:

1. Verified facts only.
2. Quality over volume.
3. Duplicate and exclusion checks before document generation.
4. Private profile data stays outside the public repository.
5. The agent stops before final submission.

## Requirements

- Python 3.10+
- Codex for the included skill-driven workflow
- Chrome integration if you want the agent to prepare signed-in application forms
- An editable `.docx` master resume and a matching PDF reference
- LibreOffice or Microsoft Word for DOCX-to-PDF export during resume tailoring

## Quick Start

```bash
git clone https://github.com/YOUR-USERNAME/supervised-job-application-agent.git
cd supervised-job-application-agent
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
job-agent init workspace
```

Then:

1. Complete `workspace/profile/*.md`.
2. Add your editable resume as `workspace/resumes/master/master_resume_template.docx`.
3. Add its PDF export as `workspace/resumes/master/master_resume_reference.pdf`.
4. Validate the workspace:

```bash
job-agent validate workspace
```

Your `workspace/` directory is gitignored by default. Treat it as sensitive.

## Install The Codex Skill

Copy or symlink the included skill into your local skills directory:

```bash
mkdir -p ~/.codex/skills
ln -s "$(pwd)/skills/job-application-assistant" ~/.codex/skills/job-application-assistant
```

Restart Codex if the skill is not immediately listed. Invoke it with:

```text
Use $job-application-assistant and start a supervised batch.
Prioritize roles posted within the last three days and stop before Submit.
```

## CLI

Create a private workspace:

```bash
job-agent init workspace
```

Validate required profile and resume assets:

```bash
job-agent validate workspace
```

Create a job folder after checking the tracker for duplicates:

```bash
job-agent new-job workspace \
  --company "Example Company" \
  --role "Analytics Engineer" \
  --url "https://example.com/jobs/123"
```

Run a first-pass keyword score:

```bash
job-agent score workspace/applications/by_job/.../job_description.md --json
```

Log a reviewed job:

```bash
job-agent log workspace \
  --company "Example Company" \
  --role "Analytics Engineer" \
  --url "https://example.com/jobs/123" \
  --score 84 \
  --status ready_for_review
```

Scan the public repository before publishing:

```bash
job-agent privacy-check .
```

The fit score is only triage. The agent must still evaluate the full job description against verified facts, seniority, location, compensation, work authorization, and exclusions.

## Application Lifecycle

```mermaid
flowchart LR
    A[Find recent role] --> B[Archive posting]
    B --> C[Check duplicate and exclusions]
    C --> D[Evaluate fit]
    D --> E[Duplicate master DOCX]
    E --> F[Tailor with verified facts]
    F --> G[Export and inspect PDF]
    G --> H[Prepare browser form]
    H --> I[Human review]
    I --> J[Explicit approval]
    J --> K[Optional submission]
```

## Safety Boundaries

The included workflow requires the agent to stop or ask for help when it encounters:

- Final submission
- CAPTCHAs, assessments, interviews, or recorded responses
- Passwords, one-time codes, security answers, or identity documents
- Legal acknowledgements or signatures
- Ambiguous immigration or work-authorization questions
- Criminal history, security clearance, export control, drug screening, conflicts of interest, or similar sensitive declarations
- Missing facts that would otherwise require guessing

See [docs/safety-model.md](docs/safety-model.md) for the complete model.

## Privacy

Never commit a real workspace. It can contain contact information, employment history, demographic answers, application URLs, and immigration details.

The repository ignores common private artifacts, including `workspace/`, resumes, PDFs, generated application folders, and local environment files. The privacy scanner catches common personal data in text files, but it is a backstop, not a guarantee.

See [docs/privacy.md](docs/privacy.md) before publishing a fork.

## Project Structure

```text
src/job_application_agent/    Python package and CLI
skills/job-application-assistant/  Reusable Codex skill
tests/                        Unit and CLI tests
docs/                         Setup, workflow, privacy, and safety guides
.github/                      CI and contribution templates
```

## Development

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
job-agent privacy-check .
```

## Status

This project is an early, practical release. Browser form preparation depends on the application site and should always remain supervised.

## License

MIT. See [LICENSE](LICENSE).


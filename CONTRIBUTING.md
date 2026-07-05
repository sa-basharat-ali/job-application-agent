# Contributing

Contributions are welcome when they preserve the project's human-supervised and privacy-first model.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python -m unittest discover -s tests -v
```

## Pull Requests

- Keep changes focused.
- Add tests for behavior changes.
- Run `job-agent privacy-check .` before committing.
- Never include real resumes, application forms, contact details, tracker data, or browser screenshots.
- Do not weaken final-submit, legal, authentication, CAPTCHA, or sensitive-question safeguards.

## Design Direction

Good contributions improve portability, auditability, document quality, duplicate prevention, or safe browser handoff. Features that optimize unsupervised application volume are out of scope.


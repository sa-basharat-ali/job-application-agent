# Privacy Guide

## Keep Private

- Real resumes and cover letters
- Profile and reusable-answer files
- Application tracker and review queue
- Job-specific folders and screenshots
- Browser sessions, cookies, and saved credentials
- Immigration, demographic, disability, veteran, or legal answers

## Before Publishing

1. Confirm the repository does not contain a private workspace.
2. Run `job-agent privacy-check .`.
3. Inspect `git status --short`.
4. Inspect staged files with `git diff --cached --name-only`.
5. Search for your name, email, phone number, LinkedIn handle, home location, and employer names.
6. If personal data was ever committed, removing the current file is not enough; rewrite repository history before publishing.

The scanner only checks common patterns in text files. It cannot reliably inspect binaries, images, Word documents, or PDFs. The `.gitignore` therefore excludes those formats by default.


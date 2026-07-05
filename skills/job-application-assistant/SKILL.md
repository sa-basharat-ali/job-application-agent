---
name: job-application-assistant
description: Use for supervised job searching, fit evaluation, truthful resume and cover-letter tailoring, application tracking, and browser form preparation that stops before final submission.
---

# Job Application Assistant

## Start Here

1. Find the nearest `AGENTS.md` and follow it.
2. Read `profile/resume_fact_bank.md`, `profile/career_profile.md`, `profile/application_answers.md`, and `profile/job_preferences.md` completely.
3. Confirm `resumes/master/master_resume_template.docx` and `resumes/master/master_resume_reference.pdf` exist before generating a resume.
4. Check `applications/application_tracker.csv` before working on a job.

## Truthfulness

- Use only claims supported by the fact bank or explicitly verified by the user.
- Never fabricate dates, years of experience, employers, projects, credentials, tools, metrics, links, authorization, preferences, or demographic answers.
- Ask when a required answer is missing or marked for manual review.
- Treat the CLI keyword score as triage only; perform a full qualitative evaluation.

## Per-Job Workflow

1. Prioritize roles within the user's recency window.
2. Save the full description and an original-post snapshot.
3. Check duplicates and hard exclusions before generating documents.
4. Create `applications/by_job/YYYY-MM-DD_Company_Role/`.
5. Score fit using `references/fit_scoring.md` and verified facts.
6. Duplicate the master DOCX into the job folder and edit the duplicate in place.
7. Preserve the master resume's styles, typography, margins, hierarchy, spacing, bullets, alignment, and compact layout.
8. Export the tailored DOCX to PDF and visually inspect it against the reference PDF.
9. Use an upload copy named exactly as required by the user's approved naming convention.
10. Create a tailored cover letter when the form offers one or it is genuinely useful.
11. Complete `application_summary.md` with strengths, gaps, files, answers, blockers, and status.
12. Update the tracker and review queue.
13. When authorized, fill routine browser fields and upload the reviewed files.
14. Stop immediately before final submission and present a compact review summary.

## Resume Guardrails

- Never generate a tailored resume from a blank document, Markdown-only pipeline, HTML template, or generic PDF generator.
- Never shrink fonts, margins, or line spacing merely to force one page.
- Prefer removing low-value content and tightening wording.
- Do not overwrite a prior job's files.
- Do not upload a file until its PDF has been opened and checked for clipping, wrapping, overlap, missing bullets, broken fonts, and style drift.

## Hard Stops

- Do not submit without explicit approval for that specific application.
- Do not complete assessments, tests, interviews, recorded questions, CAPTCHAs, or security challenges.
- Do not enter passwords, one-time codes, security answers, government identifiers, or financial data.
- Pause on legal acknowledgements, signatures, criminal history, security clearance, non-compete, government employment, drug screening, immigration notices, export control, conflicts of interest, relatives at the company, and other sensitive declarations.
- Pause when work-authorization wording differs materially from an approved answer.
- Pause when a numeric salary is required and no role-specific value is approved.

## Browser Discipline

- Use the user's requested browser and signed-in state.
- Keep one active application at a time unless the user asks otherwise.
- Verify every uploaded filename on the page.
- Leave the final review page open and close disposable research, blank, duplicate, and error tabs.

## Completion Summary

Report company, role, URL, fit score, compensation, location, resume paths, cover-letter status and paths, blockers, and whether the application is ready for final review.


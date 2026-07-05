# Setup Guide

## 1. Install

Clone the repository, create a virtual environment, and install the CLI in editable mode.

## 2. Initialize

Run `job-agent init workspace`. The generated directory contains only placeholders.

## 3. Build The Fact Bank

Read the master resume line by line and record only defensible facts in `profile/resume_fact_bank.md`. Include dates, role titles, tools, education, and metrics exactly as supported.

## 4. Add Reusable Answers

Complete `profile/application_answers.md`. Put uncertain or sensitive answers under `Manual Review Required`. Never ask the agent to infer work authorization.

## 5. Set Preferences

Define target roles, location constraints, compensation floors, seniority, exclusions, and sponsorship rules in `profile/job_preferences.md`.

## 6. Add Resume Assets

Place the editable master resume at `resumes/master/master_resume_template.docx` and its matching PDF at `resumes/master/master_resume_reference.pdf`.

The agent duplicates and edits the DOCX. It should not rebuild the resume from Markdown or HTML because doing so often destroys carefully tuned formatting.

## 7. Validate

Run `job-agent validate workspace` and resolve every reported item.

## 8. Install The Skill

Symlink or copy `skills/job-application-assistant` into `~/.codex/skills/`, then restart Codex if necessary.


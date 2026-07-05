# Customization

## Naming

The public skill deliberately does not hard-code a candidate name. Add the required upload filename to your private `AGENTS.md` if application portals should always receive a specific name.

## Fit Scoring

The CLI score is a conservative keyword signal. Extend `DEFAULT_POSITIVE_TERMS` and `DEFAULT_RISK_TERMS` in `core.py` for your role family, but keep final evaluation qualitative.

## Skip Rules

Put personal exclusions in `workspace/profile/job_preferences.md`, not in the public skill. Examples include industries, locations, compensation, sponsorship constraints, seniority, and travel.

## Browser Workflow

The skill is browser-agnostic until the user requests a signed-in browser. Keep one live application at a time and preserve only the page requiring review or manual action.

## Resume Format

Use your own editable Word resume as the template. The repository does not ship a generic resume because tailoring should preserve the applicant's chosen design and should not publish personal data.


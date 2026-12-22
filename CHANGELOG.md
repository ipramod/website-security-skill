# Changes

## 0.2.0

- Added skills for Supabase, Firebase, AI features, WordPress and Docker. Each can be installed separately.
- Added a [browser demo](examples/demo/index.html) and [two reusable checks](skills/website-security/references/regression.md) for order privacy and form retries.
- The offline checker can now write a printable HTML report. Use `--format html` with an optional JSON baseline. Markdown remains the default.
- The [example pull request workflow](examples/website-security.yml) compares the base and proposed settings. It still checks all current high and critical flags.
- The installer now includes the JavaScript helpers with the general skill. To update a manual installation, keep local edits and replace the complete skill folder after reviewing the changes. The Python checker needs the new `html_report.py` module.

## 0.1.0

The first version included the general website review, seven specialist skills, a local configuration checker and an offline installer.

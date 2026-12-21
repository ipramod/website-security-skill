# Optional evidence for a release review

The Python helper checks a fixed set of local settings. Use it only for a relevant project and a trusted installation. The skill works without it. It cannot observe a host's settings, a user's identity or the result of an API call.

If Python 3.10+ is already available, resolve `SKILL_DIR` to this skill directory, `PROJECT` to the website root and `PRIVATE` to an existing private directory outside the website. Use fresh filenames.

```sh
python -I -S "$SKILL_DIR/scripts/review.py" "$PROJECT" --format json --output "$PRIVATE/before.json"
```

Each rule shows its first matching line per file. Check other occurrences, overrides and the active production profile. Exit 2 indicates a gap or input error. An empty list does not establish a pass for behavior the helper never tested.

For existing npm, Composer or pip-audit JSON evidence, add one `--audit PATH` per report. Confirm the scope, date and lockfile match separately. Do not run networked audits automatically. If evidence is missing or stale, mark dependency status unknown.

After the user approves fixes, run the relevant regression tests first. Then compare the same project and audit order, supplying updated evidence when dependencies changed.

```sh
python -I -S "$SKILL_DIR/scripts/review.py" "$PROJECT" --baseline "$PRIVATE/before.json" --output "$PRIVATE/after.md"
```

A disappeared flag needs independent verification. A moved file may show up as a new item and a removal. Use the release report to reconcile distinct causes and evidence. Keep filenames and package names private.

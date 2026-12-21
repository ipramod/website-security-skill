"""Import existing audit evidence. Never invoke package managers or follow advisory URLs."""

import re

from policy import LEVELS

FIX = ("Confirm the locked version against the original advisory. "
       "Review the smallest supported update, run tests and refresh the audit.")


def require(condition):
    if not condition:
        raise ValueError("Unrecognized or incomplete audit")


def packages(data):
    """Return the tool and a severity per affected package. Preserve unknown severity."""
    affected = {}
    if isinstance(data, dict):
        require(not data.get("error") and not data.get("errors"))
    if isinstance(data, dict) and data.get("auditReportVersion") == 2:
        tool = "npm"
        entries = data["vulnerabilities"]
        require(isinstance(entries, dict))
        for name, issue in entries.items():
            level = issue["severity"]
            require(level in (*LEVELS[:4], "info", "moderate"))
            affected[name] = {"moderate": "medium", "info": "low"}.get(level, level)
    elif isinstance(data, dict) and "advisories" in data:
        tool = "composer"
        entries = data["advisories"]
        require(isinstance(entries, dict) or entries == [])
        require(not data.get("ignored-advisories"))
        for name in entries:
            issues = entries[name]
            require(isinstance(issues, list) and issues)
            require(all(isinstance(issue, dict) for issue in issues))
            levels = [issue.get("severity") or "review" for issue in issues]
            require(all(level in LEVELS for level in levels))
            affected[name] = "review" if "review" in levels else min(levels, key=LEVELS.index)
    else:
        tool = "pip-audit"
        entries = data["dependencies"] if isinstance(data, dict) else data
        require(isinstance(entries, list) and entries)
        for entry in entries:
            require(isinstance(entry, dict) and not entry.get("skip_reason"))
            require(isinstance(entry["vulns"], list) and entry["name"] and entry["version"])
            if entry["vulns"]:
                affected[entry["name"]] = "review"
    for name in affected:
        require(isinstance(name, str) and re.fullmatch(r"@?[a-zA-Z0-9_.-]{1,214}(?:/[a-zA-Z0-9_.-]{1,214})?", name))
    return tool, affected

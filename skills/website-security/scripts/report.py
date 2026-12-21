"""Keep reproducible policy observations separate from tested fixes."""

from collections import Counter
from urllib.parse import quote

from policy import LEVELS, RULES


def finding(rule, path, line=None):
    severity, message, fix = RULES[rule]
    return dict(rule=rule, path=path, line=line, severity=severity, message=message, fix=fix)


def identity(item):
    # Line numbers are evidence, not identity. Moving an assignment isn't a fix.
    return item["rule"], item["path"]


def compare(before, after):
    if (before["schema"] != after["schema"] or before["audits"] != after["audits"]
            or before["tracked_tree"] != after["tracked_tree"]
            or before["gaps"] != [] or not isinstance(before["findings"], list)):
        raise ValueError("Incompatible baseline")
    old = {}
    for item in before["findings"]:
        rule, path = identity(item)
        level = item["severity"]
        if (rule not in RULES and rule != "DEPENDENCY" or level not in LEVELS
                or not isinstance(path, str) or (rule, path) in old):
            raise ValueError("Invalid baseline row")
        old[rule, path] = level

    current = {identity(item): item["severity"] for item in after["findings"]}
    missing = [
        {"rule": key[0], "path": key[1], "severity": old[key]}
        for key in sorted(old.keys() - current.keys())
    ]
    new = [
        {"rule": key[0], "path": key[1], "severity": current[key]}
        for key in sorted(current.keys() - old.keys())
    ]
    return {"before": dict(Counter(old.values())), "new": new, "no_longer_flagged": missing}


def safe(path):
    # Keep filenames inside Markdown code spans, even in a pull request.
    return quote(path, safe="/@._-", errors="surrogatepass")


def markdown(data):
    items = data["findings"]
    counts = Counter(i["severity"] for i in items)
    diff = data.get("comparison")
    lines = [
        "# Website security review", "",
        "**Incomplete review**" if data["gaps"] else "**Local configuration checks**", "",
        "**Detected stack** " + (", ".join(data["stacks"]) or "Unknown"),
        "", f"**Files read** {data['files_read']} / **Private files skipped** {data['private_files_skipped']} "
        f"/ **Links skipped** {data['links_skipped']}", "",
        "**Dependency evidence** " + (", ".join(data["audits"]) or "Unknown. No audit supplied."), "",
        "Each configuration rule shows its first match per file. Check all related settings.", "",
        "These flags need context. Authorization, data handling and runtime behavior still need tests.", "",
    ]
    if diff is not None:
        lines.extend(["| Priority | Before | New | No longer flagged | Current |", "|---|---:|---:|---:|---:|"])
        new = Counter(i["severity"] for i in diff["new"])
        gone = Counter(i["severity"] for i in diff["no_longer_flagged"])
        for level in LEVELS:
            lines.append(f"| {level.title()} | {diff['before'].get(level, 0)} | {new[level]} | "
                         f"{gone[level]} | {counts[level]} |")
        lines.extend(["", "A missing flag still needs a regression test. Renames can appear as a removal and addition."])
        if gone:
            lines.extend(["", "## Verify these changes", ""])
            for row in diff["no_longer_flagged"]:
                lines.append(f"- {row['rule']} in `{safe(row['path'])}`")
    else:
        lines.extend(["| Priority | Current |", "|---|---:|"])
        for level in LEVELS:
            lines.append(f"| {level.title()} | {counts[level]} |")
    if data["gaps"]:
        lines.extend(["", "## Coverage gaps", ""])
        for gap in data["gaps"]:
            lines.append("- `" + safe(gap).replace("%20", " ") + "`")
    lines.extend(["", "## Current flags", ""])
    if not items:
        lines.append("No matching policy flags in the files read.")
    added = {identity(i) for i in diff["new"]} if diff else set()
    for item in items:
        label = "New / " if identity(item) in added else ""
        where = safe(item["path"])
        if item["line"]:
            where += f":{item['line']}"
        lines.append(f"- **{label}{item['severity'].title()} / {item['rule']}** `{where}` "
                     f"{item['message']} {item['fix']}")
    return "\n".join(lines) + "\n"

#!/usr/bin/env python3
"""Read a local project's deployment settings without executing project code."""

import argparse
import json
import os
import stat
import sys
from pathlib import Path, PurePosixPath

# Run with python -I -S. Only add the trusted skill folder, never the project.
SCRIPTS = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(SCRIPTS))

import advisories
import html_report
import policy
import report
import stack

SKIP = {
    ".git", ".hg", ".svn", "node_modules", "vendor", "__pycache__", ".venv", "venv",
    ".next", ".nuxt", ".cache", ".terraform", ".tox", "coverage", "dist", "build",
    ".agents", ".cursor", ".claude", ".codex", ".aws", ".ssh",
}
MAX_FILE = 1024 * 1024
MAX_INPUT = 16 * MAX_FILE
MAX_FILES = 25000
MAX_BYTES = 128 * MAX_FILE
MAX_ENTRIES = 150000


def link(info):
    # Junctions can point outside the project even when is_symlink() is false.
    return stat.S_ISLNK(info.st_mode) or bool(
        os.name == "nt" and info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def read(path, limit):
    info = path.lstat()
    if link(info) or not stat.S_ISREG(info.st_mode) or info.st_size > limit:
        raise ValueError("Expected a bounded, regular file")
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit or b"\x00" in data:
        raise ValueError("Binary or oversized file")
    return data.decode("utf-8-sig")


def files(root, result):
    """Iterative walk to bound work on deep trees. No globbing through links."""
    pending = [root]
    count = 0
    while pending:
        parent = pending.pop()
        try:
            with os.scandir(parent) as entries:
                for entry in entries:
                    count += 1
                    if count > MAX_ENTRIES:
                        result["gaps"].append("Directory entry limit reached")
                        return
                    path = Path(entry.path)
                    rel = PurePosixPath(path.relative_to(root).as_posix())
                    try:
                        info = entry.stat(follow_symlinks=False)
                    except OSError:
                        result["gaps"].append(f"Cannot inspect {rel}")
                        continue
                    if link(info):
                        result["links_skipped"] += 1
                        continue
                    if stack.web_file(rel):
                        if stack.private_file(entry.name.lower()):
                            result["private_files_skipped"] += 1
                        result["findings"].append(report.finding("PUBLIC-FILE", str(rel)))
                        continue
                    if stat.S_ISDIR(info.st_mode):
                        if entry.name.lower() not in SKIP and path != SCRIPTS.parent:
                            pending.append(path)
                    elif stat.S_ISREG(info.st_mode):
                        if stack.private_file(entry.name.lower()):
                            result["private_files_skipped"] += 1
                            if result["tracked_tree"]:
                                result["findings"].append(report.finding("TRACKED-PRIVATE", str(rel)))
                        elif stack.eligible(rel):
                            yield path, rel
                    elif stack.eligible(rel):
                        result["gaps"].append(f"Skipped special file {rel}")
        except OSError:
            result["gaps"].append(f"Cannot list {parent.relative_to(root).as_posix()}")


def review(root, audits, tracked_tree):
    result = {
        "schema": 1, "stacks": [], "files_read": 0, "private_files_skipped": 0,
        "tracked_tree": tracked_tree,
        "links_skipped": 0, "audits": [], "findings": [], "gaps": [],
    }
    stacks = set()
    total = 0
    for path, rel in files(root, result):
        try:
            content = read(path, MAX_FILE)
            total += len(content.encode("utf-8"))
            if result["files_read"] >= MAX_FILES or total > MAX_BYTES:
                result["gaps"].append("Project size limit reached")
                break
            result["files_read"] += 1
            detected = stack.detect(rel, content)
            stacks.update(detected)
            for key, line in policy.check(rel, content, detected).items():
                result["findings"].append(report.finding(key, str(rel), line))
        except (OSError, ValueError, RecursionError):
            result["gaps"].append(f"Cannot read or parse {rel} within the file limit")
    if not result["files_read"] and not result["findings"]:
        result["gaps"].append("No supported files found. Confirm the project directory.")
    result["stacks"] = sorted(stacks)
    result["gaps"].sort()
    for index, path in enumerate(audits, 1):
        try:
            tool, affected = advisories.packages(json.loads(read(path, MAX_INPUT)))
        except (OSError, ValueError, TypeError, KeyError, RecursionError, OverflowError) as error:
            raise InputError(f"Audit {index} is unreadable, incomplete or in an unsupported format.") from error
        result["audits"].append(tool)
        for name, level in affected.items():
            result["findings"].append({
                "rule": "DEPENDENCY", "path": f"audit-{index}/{tool}/{name}", "line": None,
                "severity": level, "message": "The supplied audit flags this package.", "fix": advisories.FIX,
            })
    result["findings"].sort(key=lambda f: (policy.LEVELS.index(f["severity"]), f["path"], f["rule"]))
    return result


class InputError(Exception):
    """An actionable diagnostic that contains no untrusted input."""


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("project", type=Path, help="local project directory")
    parser.add_argument("--tracked-tree", action="store_true",
                        help="assume a fresh checkout and flag private filenames without reading them")
    parser.add_argument("--audit", type=Path, action="append", default=[], help="existing JSON audit, repeatable")
    parser.add_argument("--baseline", type=Path, help="previous JSON report from this project")
    parser.add_argument("--format", choices=("markdown", "json", "html"), default="markdown")
    parser.add_argument("--output", type=Path, help="write a new private file instead of stdout")
    parser.add_argument("--fail-on", choices=(*policy.LEVELS[:4], "none"), default="none",
                        help="exit 1 at this severity or higher, including unclassified advisories")
    args = parser.parse_args()
    try:
        if not args.project.is_dir():
            parser.error("Project must be a local directory")
        data = review(args.project.resolve(strict=True), args.audit, args.tracked_tree)
        if args.baseline:
            try:
                previous = json.loads(read(args.baseline, MAX_INPUT))
                data["comparison"] = report.compare(previous, data)
            except (OSError, ValueError, TypeError, KeyError, RecursionError, OverflowError) as error:
                raise InputError("Use a complete JSON baseline with the same checkout mode and audit order.") from error
        if args.format == "json":
            content = json.dumps(data, indent=2) + "\n"
        elif args.format == "html":
            content = html_report.render(data)
        else:
            content = report.markdown(data)
        if args.output:
            with open(args.output, "x", encoding="utf-8", newline="\n",
                      opener=lambda p, flags: os.open(p, flags, 0o600)) as stream:
                stream.write(content)
        else:
            sys.stdout.write(content)
    except InputError as error:
        parser.error(str(error))
    except FileExistsError:
        parser.error("Output already exists. Choose a new file.")
    except (OSError, ValueError, RuntimeError):
        parser.error("Check project access and the output directory.")
    if data["gaps"]:
        return 2
    if args.fail_on != "none":
        limit = policy.LEVELS.index(args.fail_on)
        for item in data["findings"]:
            if item["severity"] == "review" or policy.LEVELS.index(item["severity"]) <= limit:
                return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

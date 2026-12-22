#!/usr/bin/env python3
"""Optional offline installer for a local copy of the skills."""

import argparse
import os
import shutil
import stat
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "skills"
FOLDERS = {"codex": ".agents", "claude": ".claude", "cursor": ".cursor"}
SUPPORT_FILES = {"agents": {".yaml"}, "references": {".md"}, "scripts": {".py", ".js"}}


def ordinary_directory(path):
    info = path.lstat()
    return stat.S_ISDIR(info.st_mode) and not (
        os.name == "nt" and info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def catalog():
    return sorted(item.name for item in SOURCE.iterdir()
                  if ordinary_directory(item) and (item / "SKILL.md").is_file())


def install(project, agent, selected):
    parent = project.resolve(strict=True)
    if not parent.is_dir():
        raise ValueError("Expected an existing project directory.")
    for name in (FOLDERS[agent], "skills"):
        folder = parent / name
        folder.mkdir(exist_ok=True)
        if not ordinary_directory(folder):
            raise ValueError("Use an ordinary directory for the skill installation.")
        parent = folder

    # Check every requested name before copying anything. Preserve local edits.
    for name in selected:
        if os.path.lexists(parent / name):
            raise ValueError(f"{name} already exists. Review the installed copy before updating.")

    for name in selected:
        source = SOURCE / name
        destination = parent / name
        destination.mkdir()
        for folder, suffixes in SUPPORT_FILES.items():
            if not (source / folder).is_dir():
                continue
            (destination / folder).mkdir()
            for file in (source / folder).iterdir():
                if file.suffix in suffixes and not file.name.startswith(".") and file.is_file():
                    shutil.copyfile(file, destination / folder / file.name)
        shutil.copyfile(ROOT / "LICENSE", destination / "LICENSE")
        # Publish the entry point only after copying its supporting files.
        shutil.copyfile(source / "SKILL.md", destination / "SKILL.md")
        print(f"Installed {destination}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, nargs="?", help="existing website directory")
    parser.add_argument("--agent", choices=FOLDERS, default="codex")
    parser.add_argument("--skill", choices=catalog(), action="append",
                        help="choose a skill, repeat to include more (default: all)")
    parser.add_argument("--list", action="store_true", help="list available skills and exit")
    args = parser.parse_args()
    if args.list:
        print("\n".join(catalog()))
        return
    if args.project is None:
        parser.error("Pass an existing website directory or --list.")
    try:
        install(args.project, args.agent, list(dict.fromkeys(args.skill or catalog())))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

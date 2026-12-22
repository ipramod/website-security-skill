"""Compare two small settings files using the real offline checker."""

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

CHECKER = Path(__file__).resolve().parents[1] / "skills" / "website-security" / "scripts" / "review.py"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("security-demo.html"),
                        help="new HTML file for the fictional project")
    output = parser.parse_args().output.absolute()
    with tempfile.TemporaryDirectory() as work:
        site = Path(work) / "site"
        settings = site / "settings" / "production.py"
        settings.parent.mkdir(parents=True)
        baseline = Path(work) / "before.json"
        check = [sys.executable, "-I", "-S", str(CHECKER), str(site)]
        settings.write_text(
            "DEBUG = True\nALLOWED_HOSTS = ['*']\nSESSION_COOKIE_SECURE = False\n",
            encoding="utf-8",
        )
        before = subprocess.run(check + ["--format", "json", "--output", str(baseline)])
        if before.returncode:
            return before.returncode

        settings.write_text(
            "DEBUG = False\nALLOWED_HOSTS = ['bakery.example']\nSESSION_COOKIE_SECURE = False\n",
            encoding="utf-8",
        )
        after = subprocess.run(check + [
            "--baseline", str(baseline), "--format", "html", "--output", str(output),
        ])
        if after.returncode:
            return after.returncode
    print(f"Open {output} in your browser.")
    print("The sample keeps one cookie setting for you to review. Your website was not scanned.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

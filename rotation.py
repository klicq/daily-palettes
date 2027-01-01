"""Deterministic, repository-local GitHub Actions publisher. Preview by default."""

import argparse
import hashlib
import os
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import subprocess
import sys

PROJECT = "daily-palettes"
PROJECTS = (
    "grid-route", "timezone-window", "csv-reconcile", "daily-palettes",
    "solar-window", "lunar-notes", "cage-nine", "line-logic", "query-gym", "regex-reps",
)
IST = timezone(timedelta(hours=5, minutes=30))
START = date(2027, 1, 2)
OUTPUTS = ["palettes/tonal.svg","palettes/analogous.svg","palettes/complementary.svg","palettes/triadic.svg","palettes/split-complementary.svg","palettes/square.svg","palettes/tetradic.svg","palettes/spectrum.svg","themes/tonal.css","themes/analogous.css","themes/complementary.css","themes/triadic.css","themes/split-complementary.css","themes/square.css","themes/tetradic.css","themes/spectrum.css"]


def selection(day):
    """Stable ranking gives every repo the same draw without a shared credential."""
    def rank(label):
        return hashlib.sha256(f"{day}/{label}".encode()).digest()

    count = 4 + int.from_bytes(rank("count"), "big") % 5
    return sorted(PROJECTS, key=rank)[:count]


def git(*args):
    return subprocess.check_output(["git", *args], text=True, encoding="utf-8").strip()


def publish(day, preview=True):
    chosen = selection(day)
    print(day, "selected:", ", ".join(chosen), flush=True)
    marker = f"Rotation-Date: {day}"
    if not preview:
        if (os.getenv("GITHUB_REPOSITORY") != "klicq/" + PROJECT
                or os.getenv("GITHUB_REF") != "refs/heads/main"
                or os.getenv("GITHUB_EVENT_NAME") not in {"schedule", "workflow_dispatch"}):
            raise RuntimeError("Publication is restricted to the original main workflow")
        if day < START or PROJECT not in chosen:
            return
        if git("log", "-1", "--fixed-strings", "--grep=" + marker, "--format=%H"):
            print("Today's edition was already published.")
            return
    if git("status", "--porcelain"):
        raise RuntimeError("Expected a clean checkout")

    from maintenance import update

    paths, subject = update(day)
    if not set(paths).issubset(OUTPUTS):
        raise ValueError("Unexpected output path")
    if not subject.strip() or len(subject.splitlines()) != 1:
        raise ValueError("Expected a one-line description")
    for name in paths:
        file = Path(name)
        if not file.is_file() or file.is_symlink() or not file.stat().st_size:
            raise ValueError("Invalid generated output")
    if list(Path(".").glob("test*.py")):
        subprocess.run([sys.executable, "-m", "unittest"], check=True)
    if list(Path(".").glob("*.test.js")):
        subprocess.run(["node", "--test"], check=True)
    print(subject)
    if preview:
        print("Preview only. Discard this checkout after inspection.")
        return
    if not paths:
        return
    git("add", "--", *paths)
    if not git("diff", "--cached", "--name-only"):
        print("No changes to publish.")
        return
    if git("diff", "--name-only") or git("ls-files", "--others", "--exclude-standard"):
        raise RuntimeError("Unexpected changes outside the output list")
    if datetime.now(IST).date() != day:
        raise RuntimeError("Calendar date changed during generation")
    git("config", "user.name", "github-actions[bot]")
    git("config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com")
    git("commit", "--author=klicq <102643478+klicq@users.noreply.github.com>",
        "-m", subject, "-m", "Generated and tested by GitHub Actions.", "-m", marker)
    git("push", "origin", "HEAD:main")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--publish", action="store_true", help="Actions only")
    options.add_argument("--preview", type=date.fromisoformat, help="Generate locally without committing")
    options.add_argument("--plan", type=date.fromisoformat, help="Print the day's project selection")
    args = parser.parse_args()
    if args.plan:
        print(*selection(args.plan), sep="\n")
    else:
        publish(args.preview or datetime.now(IST).date(), preview=not args.publish)

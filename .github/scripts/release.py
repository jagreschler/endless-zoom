import argparse
import re
from pathlib import Path


def notes_from(body, pr_url):
    match = re.search(
        r"(?ims)^##\s*What this does and why\s*$\n(.*?)(?=^##\s|\Z)",
        body,
    )
    if match is None:
        summary = ""
    else:
        summary = match.group(1).strip()
    if summary == "":
        summary = "No summary was found in the pull request."
    return f"{summary}\n\n{pr_url}\n"


def set_version(text, version):
    updated, count = re.subn(
        r'(?m)^version = "[^"]*"',
        f'version = "{version}"',
        text,
        count=1,
    )
    if count != 1:
        raise SystemExit("pyproject.toml is missing a version")
    return updated


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pr-number", type=int, required=True)
    parser.add_argument("--pr-url", required=True)
    parser.add_argument("--body-file", required=True)
    parser.add_argument("--pyproject", required=True)
    parser.add_argument("--notes-out", required=True)
    args = parser.parse_args()
    version = f"0.{args.pr_number}.0"
    body = Path(args.body_file).read_text()
    notes = notes_from(body, args.pr_url)
    Path(args.notes_out).write_text(notes)
    project = Path(args.pyproject)
    project.write_text(set_version(project.read_text(), version))


if __name__ == "__main__":
    main()

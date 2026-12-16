import importlib.util
from pathlib import Path


def load_release():
    path = Path(".github/scripts/release.py")
    spec = importlib.util.spec_from_file_location("release_script", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_notes_keep_the_summary_and_the_pull_request_link():
    release = load_release()
    body = "\n".join(
        [
            "## What this does and why",
            "",
            "It zooms from one picture into another.",
            "",
            "## Proof",
            "",
            "ffprobe output",
        ]
    )
    notes = release.notes_from(body, "https://github.com/jagreschler/endless-zoom/pull/4")
    assert "It zooms from one picture into another." in notes
    assert "ffprobe output" not in notes
    assert notes.endswith("https://github.com/jagreschler/endless-zoom/pull/4\n")


def test_set_version_matches_the_pull_request_number(tmp_path):
    release = load_release()
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text('[project]\nname = "endless-zoom"\nversion = "0.1.0"\n')
    updated = release.set_version(pyproject.read_text(), "0.4.0")
    assert 'version = "0.4.0"' in updated
    assert 'version = "0.1.0"' not in updated
    again = release.set_version(updated, "0.4.0")
    assert again == updated

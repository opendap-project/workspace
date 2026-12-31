#!/usr/bin/env python3
"""Generate the OpenDAP project's marks: the mark, the wordmark and the vertical lockup in each colour
(svg/opendap-<form>-<colour>.svg), and the construction drawing (opendap-mark-construction.svg).

The drawing is Blackbird UI's brand engine (mark.py, outline.py, colours.py, logo.py) with its design
tokens, imported from Blackbird's published ui export at the tag component.toml pins, never from
Blackbird's sources (component export contract, rule 1).

  generate.py --plex DIR [--check]

Requires odw (to find the pinned export), fontTools, uharfbuzz and IBM Plex Sans 1.1.0 SemiBold.
Exit status: 0 current or written, 1 stale, 2 the pinned export cannot be read.
"""
import argparse
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent


def engine_dir():
    """The pinned export's brand engine folder, or an error message."""
    run = subprocess.run(
        ["odw", "component", "export", "--json", "blackbird", "ui", "--consumer", str(HERE)],
        capture_output=True, text=True,
    )
    try:
        doc = json.loads(run.stdout)
    except (json.JSONDecodeError, ValueError):
        return None, (run.stderr or run.stdout).strip() or "odw component export gave no answer"
    if not doc.get("ok"):
        return None, doc.get("error", {}).get("message", "the pinned export cannot be read")
    return pathlib.Path(doc["path"]) / "brand" / "engine", None


def load_engine():
    """Import the pinned engine's modules; returns the `logo` and `mark` modules."""
    path, err = engine_dir()
    if err:
        raise RuntimeError(err)
    sys.path.insert(0, str(path))
    import logo
    import mark

    return logo, mark


def outputs(plex):
    """{path relative to this folder: text} for every project mark."""
    logo, _ = load_engine()
    return logo.outputs(plex)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--plex", required=True, help="the ibm-plex-sans fonts/complete/otf folder (IBM Plex Sans 1.1.0)")
    ap.add_argument("--check", action="store_true", help="exit 1 if a committed file differs")
    a = ap.parse_args()
    try:
        files = outputs(a.plex)
    except RuntimeError as e:
        print(f"generate: {e}", file=sys.stderr)
        sys.exit(2)
    stale = [rel for rel, text in files.items()
             if not (HERE / rel).exists() or (HERE / rel).read_text() != text]
    if a.check:
        if stale:
            print("out of date: " + ", ".join(stale), file=sys.stderr)
            sys.exit(1)
        return
    for rel in stale:
        (HERE / rel).parent.mkdir(parents=True, exist_ok=True)
        (HERE / rel).write_text(files[rel])
        print(rel)


if __name__ == "__main__":
    main()

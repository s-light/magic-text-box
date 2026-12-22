"""Saves the station's progress as a small JSON file (on the USB stick)."""

import json
import os
import sys


def load(path):
    """The saved progress, or {} if there is none or it cannot be read."""
    try:
        with open(path, encoding="utf-8") as file:
            progress = json.load(file)
        return {
            "solved": bool(progress.get("solved")),
            "names": [str(name) for name in progress.get("names", [])],
        }
    except FileNotFoundError:
        return {}
    except (OSError, ValueError, AttributeError, TypeError) as error:
        print(f"cannot read {path}: {error}", file=sys.stderr)
        return {}


def save(path, progress):
    """Write so that a power cut leaves either the old or the new file."""
    try:
        with open(path + ".new", "w", encoding="utf-8") as file:
            json.dump(progress, file, ensure_ascii=False)
            file.flush()
            os.fsync(file.fileno())
        os.replace(path + ".new", path)
        folder = os.open(os.path.dirname(path) or ".", os.O_RDONLY)
        try:
            os.fsync(folder)
        finally:
            os.close(folder)
    except OSError as error:  # no stick: the game goes on without saving
        print(f"cannot save {path}: {error}", file=sys.stderr)

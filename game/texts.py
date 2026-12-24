"""Loads the texts. Edit them in lang/*.toml and chapters/*.toml."""

import tomllib
from pathlib import Path


def _load(path):
    with path.open("rb") as file:
        return {key: text.strip("\n") for key, text in tomllib.load(file).items()}


FOLDER = Path(__file__).parent

# one file per language: lang/de.toml, later lang/en.toml
TEXT = {path.stem: _load(path) for path in (FOLDER / "lang").glob("*.toml")}
# beside each chapter, chapters/<name>.<language>.toml: its keys are "<name>.<key>"
for path in (FOLDER / "chapters").glob("*.toml"):
    chapter, lang = path.stem.split(".")
    for key, text in _load(path).items():
        TEXT[lang][f"{chapter}.{key}"] = text


def t(key, lang="de"):
    return TEXT[lang][key]

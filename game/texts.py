"""Loads the texts from lang/*.toml. Edit the texts there."""

import tomllib
from pathlib import Path


def _load(path):
    with path.open("rb") as file:
        return {key: text.strip("\n") for key, text in tomllib.load(file).items()}


# one file per language: lang/de.toml, later lang/en.toml
TEXT = {
    path.stem: _load(path) for path in (Path(__file__).parent / "lang").glob("*.toml")
}


def t(key, lang="de"):
    return TEXT[lang][key]

"""All texts of the game. Keep lines at 32 characters or less (paper slip)."""

# German first; add "en" entries once the story is stable.
TEXT = {
    "welcome": {"de": """\
FELDSTATION 7
-- Logbuch, Seite 1 --

Oh. Das Licht geht noch.
Wer auch immer du bist:
willkommen.

Ich musste schnell weg.
Die Wesen hier sind scheu,
aber freundlich. Sie mögen
Geduld und gute Fragen.

Probier:  HILFE"""},
    "help": {"de": """\
Die Station versteht:
HILFE
SCHAUEN"""},
    "help_light": {"de": """\
Die Station versteht:
HILFE
SCHAUEN
LICHT und eine Zahl"""},
    "look": {"de": """\
Vier Lampen. Von links:
1  2  3  4
Hinter jeder wohnt ein Wesen.

Eine Notiz klebt daneben:

"Sie zeigen sich nur, wenn man
sie der Reihe nach grüßt.
Ganz rechts wohnt das Älteste.
Es kommt zuerst.
Dann das Wesen, das am
weitesten von ihm weg wohnt.
Dann der Nachbar des Ältesten.
Das Schüchterne zuletzt."

Zum Grüßen:  LICHT 2"""},
    "greeted": {"de": "Etwas raschelt. Weiter."},
    "scared": {"de": """\
Husch! Alle Lampen aus.
Die Wesen verstecken sich.
Versuch es noch einmal,
mit Geduld."""},
    "no_such_lamp": {"de": "Es gibt die Lampen 1 bis 4."},
    "solved": {"de": """\
FELDSTATION 7
-- Logbuch, Seite 2 --

Sie sind da! Alle vier.
So lange habe ich gebraucht,
und du hast es geschafft.

Das Älteste hat auf den Deckel
gezeigt. Darunter liegt etwas,
das ich nicht mehr holen
konnte.

Die nächste Seite fehlt noch."""},
    "already_solved": {"de": """\
Die vier Wesen sind schon wach.
Sie blinzeln dir zu."""},
    "unknown": {"de": """\
Das verstehe ich nicht.
Probier:  HILFE"""},
}


def t(key, lang="de"):
    return TEXT[key][lang]

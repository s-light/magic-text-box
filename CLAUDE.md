# CLAUDE.md

## Commits and pull requests

No Claude attribution in commit messages, pull request titles or descriptions,
code comments or docs: no `Co-Authored-By: Claude`, no "Generated with Claude Code"
line, nothing similar.

## Project

A screen-free "mystery console" for a school: pupils (mostly teenagers) type on
a keyboard and get short printed answers. LEDs light up, and solving the puzzles
makes a servo open a lid.

Story frame: a field researcher's station ("Feldstation 7" in the draft slip)
and its logbook. The box is the station, the printer is the logbook. Friendly
fantasy, warm and a bit mysterious, never scary. Only the owner's own ideas, no
existing book or author world.

Status (2026-12-22): concept phase. No code yet, printer chosen but not yet
received.

## Privacy

This repository is public. For the pupils' safety, nothing that identifies the
school or its pupils goes into files or commit messages: no names, places,
school type or pedagogy labels, dates of school events, photos (check their
location data) or pupils' own stories. Puzzle solutions may be public.

Private notes belong in `nogitsync/`, which git ignores. Do not copy details
from there into tracked files.

## Documents

- `handover.md`: main reference (story, puzzle ideas, hardware, wiring, printer
  setup, open questions). Read it before design work.

## Decided

- Scope for the first round: one opening message, 3 to 4 puzzles, one final entry that
  opens the lid. Anything more is a bonus.
- The box stands at one place and pupils use it on their own, at their own pace.
  No levels released by a teacher.
- German and English, switched by a physical switch and/or a command
  (`sprache` / `language`). Write the story in one language first.
- Controller: Adafruit Feather RP2040 USB Host with CircuitPython. The laptop
  stands in for it for now.
- Printer: CognitiveTPG A799 (80 mm direct thermal, ESC/POS), connected over
  RS-232 through a MAX3232.
- Paper must be phenol-free.

## Code structure

- Keep the game logic (`game.py`) free of hardware code. It reaches the outside
  world only through small functions such as `say(text)`, `led(n, on)` and
  `open_box()`. Only `main.py` and the hardware functions differ between laptop
  and board.
- Use plain Python that also runs on CircuitPython.
- Keep all texts in one place; the game logic contains no sentences.
- Keep the text output swappable (printer now, maybe a glow writer later).

## Constraints

- Very limited time budget. Prefer the simple solution.
- Parts must arrive quickly over the holidays, ideally from Germany (no
  AliExpress).
- Avoid waste and toxic materials where possible; vinyl is disliked.
- The board's UART is 3.3 V: never connect it to RS-232 directly. Power the
  printer from its own 24 V supply.

## Unverified

The MAX3232 pin table and wiring, the DB9 gender and pinout of the printer, and
prices and stock in the handover have not been checked. Check datasheets and the
printer guide before relying on them.

## Next step

Laptop version with the first puzzle, built so someone can play-test it.

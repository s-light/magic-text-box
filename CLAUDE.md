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

Status (2026-12-23): the first puzzle runs on the board at boot, with saved
progress and sound, and an RFID reader (PN532) reacts to three tags. Lamps are
only shown as text (no LEDs wired yet), and there is no lid servo. Printer
chosen but not yet received.

## Privacy

This repository is public. For the pupils' safety, nothing that identifies the
school or its pupils goes into files or commit messages: no names, places,
school type or pedagogy labels, dates of school events, photos (check their
location data) or pupils' own stories. Puzzle solutions may be public.

Private notes belong in `nogitsync/`, which git ignores. Do not copy details
from there into tracked files.

## Documents

- `handover.md`: main reference (story, puzzle ideas, open questions). Read it
  before design work.
- `hardware.md`: current hardware decisions, work-in-progress ideas, printer
  setup and wiring. Put hardware changes there.

## Decided

- Scope for the first round: one opening message, 3 to 4 puzzles, one final entry that
  opens the lid. Anything more is a bonus.
- The box stands at one place and pupils use it on their own, at their own pace.
  No levels released by a teacher.
- German and English, switched by a physical switch and/or a command
  (`sprache` / `language`). Write the story in one language first.
- Some puzzles are English only, on purpose: it gets players talking to each
  other and asking for help.
- Controller: Banana Pi BPI-M2 Berry, Linux and Python, reachable with
  `ssh magic-text-box`. The game is developed on the laptop and copied over.
  A microcontroller is added only if a special sensor or similar needs it; none is
  needed now.
- The system is to run read-only so that power cuts do no harm (not set up
  yet). Game progress goes on a separate USB stick. It is shared: what one player solves stays solved for
  everyone. Typed names are saved there too; the stick never goes into the repo.
- Printer: CognitiveTPG A799 (80 mm direct thermal, ESC/POS), with USB and
  RS-232. Which of the two to use is open.
- Paper must be phenol-free.

## Code structure

- The RFID reader is hardware code (`rfid.py`, `pn532.py`); tags reach the game
  through `Game.tag(uid)`, never as typed text.
- Play on the laptop: `python3 game/main.py`. Tests:
  `python3 -m unittest discover game`.
- The game lives in `game/`, the board setup in `board/`.
- Board: `board/deploy.sh` copies the game over and restarts it.
  `board/install.sh` (once, with sudo) makes it start at boot on `tty1`.
  `board/reset-progress.sh` makes the station forget puzzles and names.
- Keep the game logic (`game.py`) free of hardware code. It reaches the outside
  world only through small functions such as `say(text)`, `led(n, on)` and
  `open_box()`. Only `main.py` and the hardware functions differ between laptop
  and board.
- Use plain Python with as few dependencies as possible.
- Keep all texts in one place (`game/lang/*.toml`, one file per language); the
  game logic contains no sentences. Style marks are listed at the top of the
  file and handled in `style.py`.
- Puzzle logic and hardware actions are Python; text files hold only text.
- Keep the text output swappable (printer now, maybe a glow writer later).

## Constraints

- Very limited time budget. Prefer the simple solution.
- Parts must arrive quickly over the holidays, ideally from Germany (no
  AliExpress).
- Avoid waste and toxic materials where possible; vinyl is disliked.
- A board UART is 3.3 V: never connect it to RS-232 directly (use a MAX3232 or a
  USB-to-RS232 adapter). Power the printer from its own 24 V supply.

## Unverified

The MAX3232 pin table and wiring, the DB9 gender and pinout of the printer, and
prices and stock in `hardware.md` have not been checked. Check datasheets and the
printer guide before relying on them.

## Next step

Wire the APA102 LEDs through the 74AHCT125 (`hardware.md`, "Lights"), then make
`led(n, on)` light them. After that: `handover.md`, section 5.

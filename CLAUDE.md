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

Status (2026-12-24): the first puzzle runs on the board at boot, with saved
progress and sound, and an RFID reader (PN532) reacts to three tags. APA102 LEDs:
four lamps that fade (also shown as text) and a fifth that breathes. The board's
SD card is read-only. There is no lid servo yet; the printer works on the
laptop and is not yet connected to the board.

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
- The system runs read-only so that power cuts do no harm. Game progress goes on
  a separate USB stick. Puzzles are solved per typed name: a new name starts
  fresh, as does a visitor who skips the name. Names are saved there too; the stick never goes into the repo.
- Printer: CognitiveTPG A799 (80 mm direct thermal, ESC/POS), with USB and
  RS-232. Which of the two to use is open.
- Paper must be phenol-free.

## Code structure

- The RFID reader is hardware code (`hardware/rfid.py`, `hardware/pn532.py`); tags reach the game
  through `Game.tag(uid)`, never as typed text.
- The rotary knob is hardware code (`hardware/knob.py`); it reaches the game through
  `Game.turn` and `Game.push`.
- On the laptop, `MTB_SIM=1 python3 game/main.py` takes `:+5`, `:push` and
  `:<tag number>` as knob and tags; `MTB_CHAPTER=pixels` starts in that
  chapter.
- The LEDs are hardware code too (`hardware/lights.py`,
  `hardware/apa102.py`); the game only calls
  `led(n, on)`. The strip's areas are at the top of `lights.py`.
  It uses Adafruit's CircuitPython `PixelBuf`; the libraries are copied
  unchanged into `game/vendor/`.
- Saved progress may arrive after the game has started (`storage.Stick`,
  `Game.restore`): the game does not wait for the stick.
- Play on the laptop: `python3 game/main.py`. Tests:
  `python3 -m unittest discover game`.
- The game lives in `game/`, the board setup in `board/`. Hardware code is
  in `game/hardware/`, the tests are in `game/tests/`.
- Board: `board/deploy.sh` runs the tests, copies the game over and restarts it,
  unlocking the card for the copy. No password needed.
  `board/reset-progress.sh` makes the station forget puzzles and names.
- `board/install.sh` (start at boot on `tty1`) and `board/readonly-root.sh` need
  the sudo password, so the owner runs them. A changed
  `board/magic-text-box.service` takes effect only through `install.sh`, after
  `board/readwrite.sh`.
- The story is in chapters, one file each in `game/chapters/` with its texts
  beside it; the order is `CHAPTERS` in `chapters/__init__.py`. `game.py` keeps
  the name question, `tschüss`, `hilfe`, `schauen` and the saved progress.
- Keep the game logic (`game.py`, `chapters/`) free of hardware code. It reaches the outside
  world only through small functions such as `say(text)`, `led(n, on)` and
  `open_box()`. Only `main.py` and the hardware functions differ between laptop
  and board.
- Use plain Python with as few dependencies as possible (no `pip` on the board).
- Texts are in `game/lang/*.toml` (the station's own) and beside each chapter
  (`<chapter>.<language>.toml`); the game logic contains no sentences. Style marks are listed at the top of the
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

See `handover.md`, section 5.

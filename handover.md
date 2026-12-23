# Handover: Screen-free Mystery Console

Status as of 2026-12-23. Story and audience added 2026-12-22. Written for moving the project into a repository and continuing with Claude CLI.

## 1. Goal

A device without a classic screen that shows text answers to a user. It is for a screen-free project at a school. It combines a mystery box to solve with learning about programming along the way.

Constraints from the owner:
- Very limited time budget.
- Holiday period: parts must come quickly, ideally from Germany (AliExpress is out).
- Avoid waste and toxic materials where possible. Normal thermal paper is rejected (BPA/BPS). Phenol-free (bluish) paper is acceptable. Vinyl is disliked.
- The owner likes glow-in-the-dark effects.
- Comfortable with SMD soldering.
- Prefers CircuitPython for simple boards. A PocketBeagle 2 was considered for a more complex version.

## 2. Concept

A "mystery console": a keyboard in, short printed answers out, with LEDs and a servo-opened lid.

```
> help
I KNOW: LOOK, LIGHT, OPEN
> open
LOCKED. FIND THE CODE.
> light 3
(LED 3 goes on)
```

- Students discover commands as they solve puzzles.
- Early idea for levels (about 8 to 10, one per school day, later reduced to 3 to 4 puzzles, see 2b): sequences, loops ("repeat 3 times"), binary numbers, secret codes, logic puzzles. A late level could unlock simple Python (`6*7`, a `for` loop that blinks LEDs).
- The final correct code makes the servo open the box and reveal something.
- Earlier alternative that was not chosen: a servo letter pointer plus numbered cards. It was dropped because the console needs whole lines of text.
- Build one level completely first and let someone test it. New levels are then mostly new content and a few lines of code.

## 2b. Context, story and direction (decided 2026-12-22)

**Audience and setting**
- First round: mostly teenagers.
- A screen-free project at the school is the seed of this. It has also been on the owner's "like to build" list for a long time.
- Storytelling is a main interest of the owner and is the frame of the project.

**Pedagogical principle**
- Treat the box as a *prepared environment*, not as a lesson with levels released by a teacher. It stands in the building, anyone can walk up and type, and students work at their own pace, alone or in small groups. This also reduces the supervision effort.

**Story frame (chosen)**
- **Field station plus logbook.** A field researcher left a station behind. She studied the friendly Wesen living around the school and could not finish her work.
- The box is her station. The printer is her logbook. Each solved puzzle prints a new entry. Students collect the slips and glue them into a book or onto a wall next to the station.
- Tone: friendly fantasy, warm and a bit mysterious, never scary. Shy, curious, helpful Wesen. No existing book or author world, only the owner's own ideas.
- "Machine learning to speak" was liked as an idea but judged too technical as the frame.
- The printer is heavy (about 2 kg), so the station is **stationary** at one place in the building. This becomes part of the story: it was always there and has now woken up.
- A big, elaborate story is too much to prepare for this round.

**Scope for the first round**
- One opening message, 3 to 4 puzzles, one final entry that opens the lid (servo). Anything more is a bonus.
- Pupils' own stories: the last entry says the researcher left room for others to add their observations. Pupils write and pin their own entries next to the station. In the next round the best ones can be typed into the box. This needs no extra technology now.

**Puzzle directions** (mix of digital and analog, fitting "no screens")
- Command line: `help` lists a new command each time a puzzle is solved.
- Programming: small things like `repeat 3 hi`.
- Mystery: codes that only make sense with an object in the room or outside.
- Out of the box: the answer is on the back of the slip, or only visible under violet light.
- Binary or Morse with stones, sticks or flashes of light. Ciphers whose key is a real object in the garden or forest. Measuring something outside (tree height, temperature) and typing the result as the code. Carrying a printed slip to another place in the school.
- Still open: which direction is the heart of the project (command line, programming, mystery, out-of-the-box). Suggested test: write one short puzzle for each and see which one is most fun to build.

**Draft of the first slip** (an early test of the voice; the texts now in the game
are in `game/lang/de.toml`):

```
FELDSTATION 7
-- Logbuch, Seite 1 --

Oh. Das Licht geht noch.
Wer auch immer du bist: willkommen.

Ich musste schnell weg.
Die Wesen hier sind scheu,
aber freundlich. Sie mögen
Geduld und gute Fragen.

Probier:  HILFE
```

**Languages: English and German**
- Some puzzles are English only, on purpose: it gets players talking to each other and asking for help.
- The box supports both, switched by a physical switch (toggle or turning knob, one input pin) and/or a command (`sprache` / `language`). The command also works on the laptop.
- Keep all texts in one place so the game logic never contains a sentence. Write the story in one language first and translate when it is stable.

```python
TEXT = {
    "welcome": {"en": "The lamp still works. Welcome.",
                "de": "Das Licht geht noch. Willkommen."},
}

lang = "de"   # later: read from the switch

def t(key):
    return TEXT[key][lang]
```

- Printer: needs the right code page for ä, ö, ü, ß. See the A799 programming guide. The first test slip should contain all four characters.
- Keyboard: set the German layout in the operating system of the single-board computer.
- An ordinary keyboard is used for now.

**Look: magical artifact**
- The owner wants a magical artifact, not an office computer.
- The slip should come out of something that looks intentional: a carved opening, a drawer or a "mouth". The printer needs a door or slot for paper rolls.
- The keyboard can hide under a lid or in a sliding drawer.
- LEDs behind paper, thin wood or frosted glass look like magic lights.
- Natural materials (wood, stone, moss, glass jars) fit the school.
- Order of work: build the software with the printer naked on the table first, and design the outer "skin" once the story and puzzles feel right.

**Name**: undecided. Ideas: Orakel (favourite), Telex, Ticker, Kästchen, Bonbox, Glimmer (only if the glow writer comes). The field-station story may suggest its own name, such as "Feldstation 7".

## 3. Architecture decision (most important)

Keep the game logic free of hardware code. Everything the game does to the outside world goes through small functions such as `say(text)`, `led(n, on)` and `open_box()`.

- Laptop version: these functions print to the terminal. The game can be developed and tested now, with no hardware.
- Final version: only `main.py` and the hardware functions change. `game.py` stays the same.
- Use plain Python in the game, with as few dependencies as possible.
- The text output is a separate function so it can be swapped later (printer to glow writer, see section 7).

Starter idea (the real code is in `game/` and has grown since):

```python
# game.py - no hardware code in here
def handle(command, say):
    if command == "help":
        say("I KNOW: LOOK, OPEN")
    elif command == "look":
        say("A LOCKED BOX. SOMETHING RATTLES.")
    elif command == "open":
        say("LOCKED. FIND THE CODE.")
    else:
        say("I DO NOT UNDERSTAND.")
```

```python
# main.py - laptop version
from game import handle

def say(text):
    print(text)   # later: send to the printer instead

say("HELLO. TYPE HELP.")
while True:
    handle(input("> ").strip().lower(), say)
```

## 4. Hardware decisions

See [hardware.md](hardware.md).

## 5. Open items and next steps

Done: first puzzle (greet four Wesen in the right order), running on the board at
boot, texts in `game/lang/de.toml`, saved progress, rustling sound, RFID reader
with three test tags that each print their own text, APA102 LEDs (four lamps that
fade, a fifth that breathes), read-only SD card. A restart takes about 24 s,
which is fast enough.

Next is the game logic:

1. Puzzles 2 to 4 and the final entry that opens the lid. The text after the
   first puzzle hints that the Wesen whispered something. The game has no
   `open_box()` yet.
2. **RFID artifacts:** decide what the objects do in the story, hide them in the
   building. The tags so far only print a placeholder text.
3. Story frame: the game texts do not mention the researcher, the field station
   or the logbook yet.
4. English texts (`en.toml`), the `sprache` / `language` command, and the
   English-only puzzles.
5. Play test with someone who does not know the solution. Before the real start,
   run `board/reset-progress.sh`.

Hardware:

6. Amplifier behind the USB card.
7. Order missing parts early (holidays): servo. Then wire the lid servo.
8. Printer, once it arrives: see [hardware.md](hardware.md). Then add the code
   page and printer codes for the style marks (`game/style.py`). One line in the
   `look` text gets longer than 56 columns while umlauts are printed as `ue`.

### RFID

- PN532 module on I2C, see [hardware.md](hardware.md).
- A tag is its own kind of input (`Game.tag`), never typed text, so it cannot be
  taken as a name.
- Tag numbers and their texts: `TAGS` in `game/game.py`. A new tag's number is
  shown on the serial console as `[tag ...]`.
- Tags could later also identify players, instead of typed names.

## 6. Open questions to the owner

- Programming experience of the owner with Arduino-style boards (asked at the start, not answered).
- Which puzzle direction is the heart of the project (see section 2b).
- The name of the project.
- Where in the building the station stands, and how paper rolls are changed in the final housing.
- Who tests the first puzzles before the first round.

## 7. Optional: glow-in-the-dark writer (parked)

Parked because of complexity. Keep the text output swappable so it can be added later.
concept write down at: https://github.com/s-light/magic-glow-printer

## 8. Caveats

- Prices and stock were seen in web search results and may have changed. Delivery times over the holidays are unconfirmed.
- Pin tables and wiring in [hardware.md](hardware.md) come partly from general
  knowledge and must be checked against datasheets and the printer guide.
- The MAX3232 converter at Eckstein showed "not available in your delivery country" when checked.
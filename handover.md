# Handover: Screen-free Mystery Console

Status as of 2026-12-22. Story and audience added the same day. Written for moving the project into a repository and continuing with Claude CLI.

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

**Draft of the first slip** (to test the voice, not final):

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
- Keyboard: a German layout on the USB host needs a layout setting (`usb_host.set_user_keymap()` in CircuitPython). On the laptop it works normally.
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
- Use plain Python in the game, because CircuitPython lacks many libraries.
- The text output is a separate function so it can be swapped later (printer to glow writer, see section 7).

Starter code:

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

### Controller
- Keyboard input needs a board that can act as a **USB host**. A classic ESP32 cannot.
- Chosen direction: **Adafruit Feather RP2040 USB Host** with CircuitPython. Adafruit has a keyboard guide for it: https://learn.adafruit.com/using-a-keyboard-with-usb-host/overview
- In CircuitPython the USB keyboard appears as `sys.stdin`. Other boards with USB host (Metro RP2350, Fruit Jam) also work. Keyboards connected directly work from CircuitPython 10.0.0-beta.3 on; earlier versions needed a hub (per the Adafruit guide).
- PocketBeagle 2 (real Linux) is an alternative. Its USB-C port is meant for connecting to a PC, so a keyboard needs extra wiring or a cape such as the TechLab Cape. Only worth it if real Linux commands are central.
- For now the laptop is the controller (see section 3).

### Printer: CognitiveTPG A799 (chosen, not yet received)
- 80 mm direct-thermal receipt printer, ESC/POS emulation (TPG and ESC/POS), 203 dpi.
- Interfaces on the listing: USB and a 9-pin RS-232C serial port (seen in photos). The printer guide only says "9-pin RS-232C", so **male or female is unknown**. Check when it arrives.
- Operating voltage 24 V DC, external power supply, about 2.3 A for the 55 W unit. Confirm the supply is included.
- Paper: 80 mm wide (also 58, 60, 82.5 mm), roll diameter up to 90 mm.
- It also supports two-colour printing, but that needs special two-colour paper. Plan on one colour.
- Programming guide: https://docplayer.net/14310681-Programming-guide-a799-two-color-thermal-receipt-printer-includes-tpg-logoez-colorization-information.html
- The alternative considered was a Toshiba TRST-A10 (also ESC/POS, USB and RS-232). The A799 was chosen by the owner.
- First steps when it arrives:
  1. Print the configuration slip from the printer menu (the user guide shows how). It lists the serial settings such as baud rate. Make sure the interface is set to RS-232.
  2. Check the USB mode ("Native" or "Printer Class"). In printer class mode, data goes through the operating system, not a COM port.
  3. Use 80 mm phenol-free rolls.
- On the laptop, USB can be used for first tests. A USB-to-RS232 adapter allows testing with the same bytes the board will send later.
- Printer test code (CircuitPython, set the baud rate from the slip):

```python
import board, busio

uart = busio.UART(board.TX, board.RX, baudrate=19200)  # use the value from your slip

def say(text):
    uart.write((text + "\n").encode("ascii", "replace"))

say("HELLO. I AM THE MYSTERY BOX.")
say("\n\n\n")  # feed the paper so you can read it
```

- German umlauts print as `?` in this simple version. Write ae, oe, ue for now. Look up the printer's code page later.
- Alternatives for text output that were dropped: used Epson TM-T88 (about 20 to 120 euro on Kleinanzeigen, wide range), 58 mm TTL modules (about 26 to 44 euro). The owner found a cheaper TPG offer.

### RS-232 level shifting
The board's UART is 3.3 V. RS-232 swings up to about ±12 V, so never connect them directly.

Option A (quick, recommended first): ready-made **MAX3232** breakout.
- Seeed Studio RS232 to TTL converter (MAX3232IDR) at Eckstein: https://eckstein-shop.de/Seeed-Studio-RS232-to-TTL-Conveter-MAX3232IDR. 4.95 euro plus shipping. Has a female DB9 socket and TX/RX LEDs per the owner. When checked, the page said the item is not available in the delivery country (possibly because of where the request came from). **Verify in the cart.**
- Make sure it is MAX3232 (3.3 V), not the older MAX232 (5 V).
- A DB9 socket on the board only plugs straight into a printer that has pins. Otherwise a gender changer is needed.

Option B (compact, later): bare chip **MAX3232CSE+** (Reichelt, about 2.50 euro, supply 3.3 to 5.5 V, narrow SO-16) on a small SO-16 adapter board with a solder DB9 plug, built into the printer's connector tray.
- Parts: SO-16 narrow adapter board (150 mil, 1.27 mm pitch), 5 x 100 nF ceramic capacitors, solder-type DB9 plug of the right gender, thin 4-wire cable (3.3 V, GND, TX, RX).
- Wiring (verify against the datasheet before soldering):

| Chip pin   | Connect to                     |
| ---------- | ------------------------------ |
| 1 and 3    | capacitor between them         |
| 4 and 5    | capacitor between them         |
| 2          | capacitor to GND               |
| 6          | capacitor to GND               |
| 16         | 3.3 V, plus capacitor to GND   |
| 15         | GND, and DB9 pin 5             |
| 11 (T1IN)  | TX of the board                |
| 14 (T1OUT) | DB9 data input of the printer  |
| 12 (R1OUT) | RX of the board                |
| 13 (R1IN)  | DB9 data output of the printer |

- Which of DB9 pins 2 and 3 is input or output depends on the printer. Check the A799 user guide. If nothing prints, swap the two signal wires (harmless on the 3.3 V side), then check pins 2 and 3 on the RS-232 side and straight versus null-modem cable.
- Check the handshake settings on the configuration slip (XON/XOFF or none is simplest).
- Optional: connect RX so the printer can report problems such as paper out.

### Other parts for version 1
Keyboard (USB), 3 LEDs with resistors, 1 servo (lid), a box. Give the printer its own 24 V supply. Never power it from the board.

## 5. Open items and next steps

1. **Wait for the printer**, then check the DB9 gender (male = pins, female = holes) and the contents of the delivery (power supply).
2. Order, to avoid holiday delays: MAX3232 board or chip parts, and optionally one male and one female solder DB9 plug (cheap).
3. Write the first puzzles in the field-station voice (section 2b), in one language first, using the `t(key)` texts structure. Build them on the laptop using the structure from section 3 and let someone play them.
4. Print the configuration slip, set up serial, run the test code.
5. Port `main.py` to the Feather RP2040 USB Host: keyboard on `sys.stdin`, printer on UART through the MAX3232, LEDs and servo on GPIO (drive 3.3 V loads sensibly, power the servo separately if needed).
6. Plan the 3 to 4 puzzles and the final lid reveal. The earlier plan of 8 to 10 levels was reduced for the first round.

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
- Pin tables and wiring above come from general knowledge of the MAX3232 and must be checked against the datasheet and the printer guide.
- The Eckstein item showed "not available in your delivery country" when checked.
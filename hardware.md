# Hardware

Work in progress. Status 2026-12-22: board, keyboard, USB stick and speaker are
in use; no LEDs, servo or printer yet. Prices, current
figures and wiring are unverified unless stated otherwise.

## Overview

| Part | Choice | State |
| --- | --- | --- |
| Computer | Banana Pi BPI-M2 Berry | chosen, Armbian boots, SSH works |
| Printer | CognitiveTPG A799 | chosen, not yet received |
| Input | USB keyboard | ordinary keyboard for now |
| Storage for progress | Small USB stick (ext4) | in use |
| Audio | USB headphone card and 8 Ohm speaker | in use |
| RFID reader | USB keyboard type or PN532 | idea |
| Lights | A few LEDs, maybe APA102 | idea |
| Lid | Servo | |
| Power | Printer's 24 V supply plus a separate 5 V supply of about 30 W | leaning this way |

## Computer

- Boards on hand (only the M2 Berry tested): Radxa ROCK 3A, ROCK Pi 4C Plus (V1.2),
  Banana Pi BPI-M5, Banana Pi BPI-M2 Berry (V1.0).
- Decided: the M2 Berry, reachable with `ssh magic-text-box`. Armbian has a community-supported build config for it
  (`bananapim2berry.csc`), but no ready-made image turned up, so it would have
  to be built with <https://github.com/armbian/build> (not tried).
- 2026-12-22: a minimal Trixie image (kernel 6.18.70)
  built natively on an Ubuntu 26.04 laptop; boots on the board to the
  first-login setup (serial console). Ethernet, SSH and the USB keyboard work;
  no failed services. Rootless Docker
  cannot build it (no loop devices). Command:
  `./compile.sh build BOARD=bananapim2berry BRANCH=current RELEASE=trixie BUILD_MINIMAL=yes BUILD_DESKTOP=no KERNEL_CONFIGURE=no PREFER_DOCKER=no`
- Hostname of the board: `magic-text-box`.
- Wi-Fi works after installing `wpasupplicant` and adding a netplan file (set it
  to `optional: true`, mode 600). The game does not need a network.
- **No hardware PWM in this image** (M2 Berry): no PWM node in the device tree,
  and no matching overlay or driver found. For the servo, try software PWM on a
  GPIO first; fallback is a PCA9685 servo board on I2C (overlays for i2c2 and
  i2c3 exist). Neither is tested.
- M2 Berry serial console: 3-pin header CON2 (1 GND, 2 RXD, 3 TXD), 3.3 V,
  115200 8N1. Works with a Raspberry Pi Debug Probe.
- The M2 Berry itself works: the old vendor image (Ubuntu 16.04, kernel 3.10)
  boots to the login prompt.
- Runs Linux and Python. The system is to be read-only so that power cuts do no
  harm (not set up yet); game progress goes on the separate stick.
- Still open for this model: power connector and GPIO library.
- Chosen over the PocketBeagle 2 because it is faster to set up (the
  PocketBeagle 2 needs extra wiring or a cape for a keyboard).
- A microcontroller is added only if a special sensor or similar needs it. None
  is needed now.
- Dropped: Adafruit Feather RP2040 USB Host with CircuitPython.

## Game on the board

- Copy and restart: `board/deploy.sh` (from the laptop).
- Autostart, once: `ssh -t magic-text-box sudo magic-text-box/board/install.sh`.
  It runs the game on the first console (HDMI and USB keyboard) in place of the
  login prompt, and sets the German keyboard layout.
- Until the printer is there, the output is copied to the serial console (CON2,
  115200 8N1), so no screen is needed. Input stays on the USB keyboard.

## USB stick for progress

- ext4, label `mtb-progress`, mounted at `/mnt/mtb-progress` (set up by
  `board/install.sh`).
- `progress.json` holds the solved puzzles and the names players typed. Both
  apply to everyone. `board/reset-progress.sh` deletes it (from the laptop).

## Audio

- Cheap C-Media USB headphone card (ALSA name `Set`), one 8 Ohm speaker on tip
  and sleeve. Quiet, but enough for small effects. A PAM8403 amplifier module
  would make it louder.
- Sounds are WAV files in `game/sounds/`; replace them with own recordings.

## Power

- Printer: 24 V DC, about 2.3 A for the 55 W unit. Confirm that the supply is
  included.
- Everything else: a second supply, 5 V, about 30 W (6 A). The board needs
  roughly 2 to 3 A, leaving about 3 A for LEDs and servos.
- One mains cable: put a small power strip inside the box. Use enclosed,
  certified supplies, so that no mains wiring is exposed.
- Feed LEDs and servos directly from the 5 V supply, not through the board.
  Connect all grounds. Put a capacitor of about 470 uF next to the servo.
- Alternative: split the 24 V line outside the printer and use a step-down
  converter (24 V to 5 V, at least 3 A) with a fuse of about 1 A in that branch.
  This needs a supply with enough spare power (90 W or more for both).

## Lights and lid

- APA102: up to 60 mA per LED at full white (30 LEDs: up to 1.8 A). Shift data
  and clock from 3.3 V to 5 V with a 74AHCT125.
- Plain LEDs need series resistors.
- One servo opens the lid.

## Printer: CognitiveTPG A799

- 80 mm direct thermal, ESC/POS emulation (TPG and ESC/POS), 203 dpi.
- Interfaces: USB and a 9-pin RS-232C port. **Male or female is unknown.**
- Paper: 80 mm wide (also 58, 60, 82.5 mm), roll diameter up to 90 mm. Use
  phenol-free rolls.
- Two-colour printing needs special paper; plan on one colour.
- 44 columns in the standard font, 56 in the compressed one. The texts are
  written for 56, so the printer has to be set to compressed.
- About 2 kg, so the station stays in one place.
- Programming guide: <https://docplayer.net/14310681-Programming-guide-a799-two-color-thermal-receipt-printer-includes-tpg-logoez-colorization-information.html>

### First steps when it arrives

1. Check the DB9 gender and the contents (power supply).
2. Print the configuration slip from the printer menu (see the user guide). It
   lists the serial settings such as baud rate.
3. Check the USB mode ("Native" or "Printer Class") and try printing over USB
   first.
4. Print a test slip containing the German umlauts and sharp s. Until the code
   page is set up, write ae, oe, ue, ss.

## Serial connection (fallback if USB does not work out)

Set the printer's interface to RS-232. Handshake: XON/XOFF or none is simplest.

The easiest option is a USB-to-RS232 adapter with a connector that fits the
printer. Test (needs pyserial, not yet tried):

```python
import serial

# device name and baud rate depend on the setup; take the rate from the slip
with serial.Serial("/dev/ttyUSB0", 19200) as port:
    port.write(b"HELLO. I AM THE MYSTERY BOX.\n\n\n\n")
```

### Alternative: MAX3232 on the board's UART

Never connect a 3.3 V UART to RS-232 directly. Use a MAX3232 (3.3 V), not the
older MAX232 (5 V).

- Ready-made: [Seeed Studio converter at Eckstein](https://eckstein-shop.de/Seeed-Studio-RS232-to-TTL-Conveter-MAX3232IDR),
  4.95 euro plus shipping, female DB9. The page once said it could not be
  delivered to the country; check in the cart.
- Bare chip: MAX3232CSE+ (Reichelt, about 2.50 euro, SO-16 narrow) on an adapter
  board, with 5 x 100 nF capacitors, a solder DB9 plug and a 4-wire cable.

Wiring for the bare chip (check against the datasheet before soldering):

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

Which DB9 pin (2 or 3) is the printer's input depends on the printer. If nothing
prints, swap the two signal wires on the 3.3 V side, then check pins 2 and 3 and
straight versus null-modem cable.

## To do

- [x] Pick the board and boot it once
- [x] USB stick
- [ ] SD card and power supply for the final build
- [ ] RFID reader and tags
- [ ] LEDs and lid servo
- [ ] Make the system read-only
- [ ] 74AHCT125, if APA102 are used
- [ ] USB-to-RS232 adapter, if a serial fallback is wanted
- [ ] Decide where paper rolls are changed in the housing
- [ ] Later: clone the git repo onto the board, as a reference

## Parked

Glow-in-the-dark writer as a later text output:
<https://github.com/s-light/magic-glow-printer>

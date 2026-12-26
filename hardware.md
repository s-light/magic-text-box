# Hardware

Work in progress. Status 2026-12-24: board, keyboard, USB stick, speaker, RFID
reader and APA102 LEDs are in use, and the SD card is read-only; no amplifier,
servo yet. The printer has arrived and was
tested on the laptop.
Prices, current figures and wiring are unverified unless stated
otherwise.

## Overview

| Part                 | Choice                                                         | State                            |
| -------------------- | -------------------------------------------------------------- | -------------------------------- |
| Computer             | Banana Pi BPI-M2 Berry                                         | in use, SD card read-only        |
| Printer              | CognitiveTPG A799                                              | tested on the laptop             |
| Input                | USB keyboard                                                   | ordinary keyboard for now        |
| Storage for progress | Small USB stick (ext4)                                         | in use                           |
| Audio                | USB headphone card and 8 Ohm speaker                           | in use                           |
| RFID reader          | PN532 module on I2C                                            | in use                           |
| Lights               | APA102 LEDs behind a SN74LVC2T45 level shifter                 | in use                           |
| Lid                  | Servo                                                          |                                  |
| Power                | Printer's 24 V supply plus a separate 5 V supply of about 30 W | leaning this way                 |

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
- Runs Linux and Python. The SD card is read-only, so that power cuts do no harm
  (see "Read-only SD card"); game progress goes on the separate stick.
- Still open for this model: power connector and GPIO library.
- Chosen over the PocketBeagle 2 because it is faster to set up (the
  PocketBeagle 2 needs extra wiring or a cape for a keyboard).
- A microcontroller is added only if a special sensor or similar needs it. None
  is needed now.
- Dropped: Adafruit Feather RP2040 USB Host with CircuitPython.

## Game on the board

On a fresh SD card, once:

1. In Armbian's first-login setup, create the user `mtb` (the service, the
   scripts and the paths expect this name).
2. On the laptop, make `ssh magic-text-box` log in as `mtb`.
3. On the board, with a network connection, install the packages:
   `sudo apt install python3 rsync alsa-utils device-tree-compiler console-setup i2c-tools`
4. Plug in the USB stick (see below).
5. From the laptop: `board/deploy.sh`, then the autostart command below, then
   reboot the board.
6. Once everything works: lock the card, see "Read-only SD card".

Details:

- Copy and restart: `board/deploy.sh` (from the laptop).
- Autostart, once: `ssh -t magic-text-box sudo magic-text-box/board/install.sh`.
  It runs the game on the first console (HDMI and USB keyboard) in place of the
  login prompt, and sets the German keyboard layout.
- The game starts as soon as the file systems and the keyboard layout are ready,
  about 11 s after the kernel starts. It does not wait for the network or the
  stick. A restart takes about 24 s from LEDs off to LEDs on (measured).
- The output is also copied to the serial console (CON2,
  115200 8N1), so no screen is needed. Input stays on the USB keyboard.

## Read-only SD card

Set up on the board (2026-12-23). It locks the card, so that pulling the power
cannot damage the system. The progress stick stays writable. Set up once:

    ssh -t magic-text-box sudo magic-text-box/board/readonly-root.sh
    ssh -t magic-text-box sudo reboot

- `/` gets `ro` in `/etc/fstab`; `/var/log` and `/var/tmp` are in RAM; Armbian's
  RAM log and the timers that write to the card are off.
- `board/deploy.sh` unlocks the card for the copy and locks it again.
- Unlocking and locking need no password: `readonly-root.sh` adds a `sudo` rule
  for exactly these two `mount` commands.
- For other changes on the board: `board/readwrite.sh`, then `board/readonly.sh`
  (or reboot). This includes `board/install.sh` and installing packages.
- The board's clock is not saved any more. Without a network it may be wrong
  after a power cut; the game does not use it.
- Undo: `board/readwrite.sh`, copy `/etc/fstab.bak-before-ro` back, reboot. The
  switched-off services stay off.
- `systemd-networkd-persistent-storage` shows as failed on the locked card. The
  network works without it.

## USB stick for progress

- ext4, label `mtb-progress`, mounted at `/mnt/mtb-progress` (set up by
  `board/install.sh`).
- `progress.json` holds the names players typed and which of them solved the
  puzzle. `board/reset-progress.sh` deletes it (from the laptop).
- The board can take more than 5 s to see the stick, so `install.sh` waits up to
  30 s for it, in the background. A stick plugged in later is not mounted:
  reboot.

## Audio

- Cheap C-Media USB headphone card (ALSA name `Set`), one 8 Ohm speaker on tip
  and sleeve. Quiet, but enough for small effects.
- Two speakers are planned: keep sounds in stereo, some may use left and right.
  With the one speaker only the left channel is heard.
- Sounds are WAV files in `game/sounds/`; replace them with own recordings.
- The game sets the card's volume (`VOLUME` in `game/hardware/sound.py`) before each sound,
  because the card may not be there yet when the game starts.
- Next for sound, not wired yet: keep the USB card and put a PAM8406 amplifier (5 V, with volume knob)
  behind it. Speaker only between the + and - of one channel, neither to GND.
  <https://www.tinytronics.nl/en/audio/amplifiers/2x6w-stereo-audio-amplifier-mini-5v-pam8406-volume-control>
- The onboard jack is not used: its codec is disabled in the current image's
  device tree.
- No I2S on the M2 Berry's 40-pin header, whatever the vendor page suggests, so
  I2S audio boards such as the Waveshare WM8960 HAT do not work here. See
  <https://forum.banana-pi.org/t/how-to-connect-my-audio-card-with-i2s/6324/3>.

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

## Lights: APA102

Diagram of all connections, including the RFID reader and the
rotary knob:
[hw/wiring-diagram.svg](hw/wiring-diagram.svg) (generated by
`hw/generate-wiring-diagram.py`).

Wired and working (2026-12-23). Switch the board off and unplug it before wiring.

Level shifter: SN74LVC2T45DCTR (on hand), two channels with two supplies, SM8
package (pitch 0.65 mm, needs an adapter board or fine wires).

| From                                  | SN74LVC2T45 pin | To                 |
| ------------------------------------- | --------------- | ------------------ |
| Header pin 17 (3.3 V)                 | 8 (VCCB)        |                    |
| Header pin 19 (MOSI, PC0, SPI0)       | 7 (B1)          |                    |
|                                       | 2 (A1)          | DI of first LED    |
| Header pin 23 (SCLK, PC2, SPI0)       | 6 (B2)          |                    |
|                                       | 3 (A2)          | CI of first LED    |
| GND: header pin 25, 5 V supply, strip | 4 and 5 (DIR)   | all joined         |
| 5 V supply                            | 1 (VCCA)        | 5 V of the strip   |

- The chip is used from B to A: DIR to GND, B is the 3.3 V side, A the 5 V side.
  Pins 4 and 5 sit opposite each other and can simply be bridged.
- Put 100 nF from pin 1 to GND and from pin 8 to GND.
- Pinout checked against the
  [TI datasheet](https://www.ti.com/lit/ds/symlink/sn74lvc2t45.pdf).
- Fallback without fine soldering: 74HCT125 in DIL (on hand), supplied with 5 V.
- Feed the LEDs from the 5 V supply, not through the board. Up to 60 mA per LED
  at full white (30 LEDs: up to 1.8 A).
- The strip is split into areas (start index and length at the top of
  `game/hardware/lights.py`, index 0 is the first LED):

  | Area       | Index    | Shows                                     |
  | ---------- | -------- | ----------------------------------------- |
  | hidden     | 0 to 9   | nothing, not visible to the player        |
  | live-sign  | 10 to 19 | plasma, very dim while nobody is there    |
  | status     | 20 to 39 | comets from the center outward            |
  | live-sign  | 40 to 49 | plasma                                    |
  | lamps      | 50 to 53 | four lamps that fade (also shown as text) |
  | matrix     | 54 to 73 | see "Pixel matrix"                        |

- Status: green: understood, red: not understood (three comets each), orange:
  wrong lamp (three quicker comets). A written note goes beside it, not built
  yet.
- The game writes 100 LEDs (`PIXELS`), so that the rest of the connected strip
  is dark. 74 LEDs are connected now, the areas fill them exactly; more will be
  added for the matrix later.
- SPI is set up by `board/install.sh`, followed by a reboot: it enables the
  `spi-spidev0` overlay and lets the `spi` group write to `/dev/spidev0.0`.
  That overlay limits the clock to 1 MHz, which is plenty.
- The `spi-spidev0` overlay sets no pins, so on its own nothing reaches the
  header. `board/install.sh` therefore also installs `board/spi0-pins.dts`.
- Software: `game/hardware/lights.py` draws on the SPI device named in `MTB_LEDS` (set in
  `board/magic-text-box.service`) with Adafruit's CircuitPython
  `PixelBuf` (`game/vendor/`). The game switches all of them off when it is
  stopped, so also before a shutdown or reboot. Colours and times are at the top of the file,
  brightness in `game/hardware/apa102.py`. The text lamps are still shown.
- To set up: `board/deploy.sh`, then
  `ssh -t magic-text-box sudo magic-text-box/board/install.sh`, then reboot (on a
  locked card, run `board/readwrite.sh` on the board first).

## Lid

- One servo opens the lid. See "No hardware PWM" under Computer.

## Rotary knob (encoder with push button)

An extra input for one of the levels. Not wired or tried yet. It is in the
[wiring diagram](hw/wiring-diagram.svg).

| Encoder             | 40-pin header | SoC pin |
| ------------------- | ------------- | ------- |
| A (CLK)             | 29            | PH0     |
| B (DT)              | 31            | PH1     |
| push button (SW)    | 33            | PH2     |
| common (GND)        | 30            |         |

- Everything switches to GND, with the internal pull-ups. A module with a `+`
  pin gets 3.3 V (header pin 1 or 17), **never 5 V**.
- The pin names are from the BPI-M2 Ultra table (same header according to the
  vendor); check them once.
- `board/install.sh` lets the `gpio` group use the pins. Then, to check the
  wiring, on the board: `python3 magic-text-box/game/hardware/knob.py`. If it counts the
  wrong way, swap A and B.
- Software: `game/hardware/knob.py`, used by the dial chapter when `MTB_KNOB` is set (in
  the service).

## Pixel matrix

4 × 5 pixels for the memory chapters, laid out like the number pad. For now
these are index 54 to 73 of the APA102 strip, row by row from the top left
(`MATRIX` in `game/hardware/lights.py`). The matrix is not built yet, the terminal
shows the patterns. NumLock is switched on at
start, and `board/numlock.map` makes its key type `#`, so that it stays on and
is a pixel too. This needs the installed service (`board/install.sh`); on the
laptop type `#`.

## RFID reader: PN532 on I2C

Same module as in <https://github.com/s-light/haptic_audio_player>. Switch the
board off and unplug it before wiring.

```
BPI-M2 Berry, 40-pin header                          PN532 module

               (1)  (2)
   3.3 V  <----  o  o                                VCC
     SDA  <----  o  o                                GND
     SCL  <----  o  o  ---->  GND                    SDA
                 o  o                                SCL
                 :  :
              (39)  (40)

   pin 1  3.3 V  ----------------------------------  VCC
   pin 3  SDA (PB21, i2c2)  -----------------------  SDA
   pin 5  SCL (PB20, i2c2)  -----------------------  SCL
   pin 6  GND  ------------------------------------  GND
```

- Use 3.3 V, not 5 V (pins 2 and 4), so that the I2C lines stay at 3.3 V.
- Find pin 1 by the marking on the board before connecting.
- DIP switches on the module to I2C: usually first ON, second OFF. Check the
  table printed on the module.
- IRQ and RSTO stay unconnected.
- I2C address 0x24.

`board/install.sh` enables the bus (overlay `i2c2`); reboot after its first run.

Check with the reader connected (package `i2c-tools`); `24` should show up:

```
/usr/sbin/i2cdetect -y 2
```

Tested 2026-12-23: the module answers at 0x24 (firmware 1.6) with the first
switch ON and the second OFF. With both OFF it does not answer. A 4-byte tag was read.

The game uses the reader if `MTB_RFID` holds the bus number (set in
`board/magic-text-box.service`). Code: `game/hardware/rfid.py` and `game/hardware/pn532.py`.

## Printer: CognitiveTPG A799

- 80 mm direct thermal, ESC/POS emulation (TPG and ESC/POS), 203 dpi.
- Interfaces: USB and a 9-pin RS-232C port. **Male or female is unknown.**
- Paper: 80 mm wide (also 58, 60, 82.5 mm), roll diameter up to 90 mm. Use
  phenol-free rolls.
- Two-colour printing needs special paper; plan on one colour.
- 44 columns in the standard font, 56 in the compressed one. The texts are
  written for 56: the game selects compressed for each slip (`ESC SYN 1` or
  `ESC ! 1` work; `ESC M 1` does not).
- Settings on our unit: USB in "Printer Class" mode, printer mode "Native".
- Umlauts and sharp s print correctly as code page 437.
- About 2 kg, so the station stays in one place.
- Programming guide: <https://docplayer.net/14310681-Programming-guide-a799-two-color-thermal-receipt-printer-includes-tpg-logoez-colorization-information.html>

### Styles

The style marks in the texts print as `ESC E` (bold), `ESC I` (italic), `ESC -`
(underline), `GS !` (tall: double height) and `GS B` (white on black), taken from
the [A799 manual](https://www.manualsdir.com/manuals/334287/cognitivetpg-a799.html?page=51).
The printer has no strike-through, so `~~` prints as plain text.

### Script font

`§§text§§` on a line of its own prints in the owner's script font: 36 × 64 dots,
15 characters per line. The characters are sent with each slip that uses them
(`1F 26`, then `ESC %`). After a change to the font, on the laptop:

    python3 hw/generate-font.py path/to/s-light_mystic_worlds.otf

It has one case only, `i` and `j` look the same on purpose, and it has no `?` or
`!` (those print in the printer's own font).

### Feed after an answer

The print head sits low in the printer, so the newest lines are hidden. After
each answer the paper is fed on with `ESC J` (`FEED_DOTS` in `game/style.py`,
140 dots = 17.5 mm, tuned on the printer). The manual gives 144 dots (18 mm) from
the head to the cut edge. No reverse feed turned up in the manual, so the strip
stays blank. A cut feeds by itself and gets no extra feed.

### Cutting

In the texts, `!!CUT!!` cuts the slip off (`GS V 65 0`) and `!!CUTHANG!!` leaves
it hanging by a small strip (`GS V 66 0`); both feed to the knife first (from the
programming guide). A terminal shows a cutting line. With `MTB_PRINTER` set to
the printer's device and printing switched on (below), the slips are printed
there. Both cuts work on the printer.

### Printing from the laptop

The printer shows up as `/dev/usb/lp0` (or `lp1`). Your user needs the `lp`
group, once: `sudo usermod -aG lp $USER`, then log in again. Then:

    touch /tmp/mtb-print
    MTB_PRINTER=/dev/usb/lp1 python3 game/main.py

### Printing is off by default

For now, the slips only show as text. To print on the board:

    board/print.sh on
    board/print.sh off

Takes effect at once, without a restart. A reboot turns printing off again.

### Printer on the board

Not tried yet. `board/install.sh` adds a `udev` rule that names the printer
`/dev/mtb-printer`, and the service uses the `lp` group. After `board/deploy.sh`,
run `install.sh` (on a locked card, `board/readwrite.sh` first).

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
- [ ] Printer on the board
- [ ] SD card and power supply for the final build
- [x] RFID reader, three test tags
- [ ] Hide the artifacts and give the tags a purpose
- [ ] Amplifier
- [x] APA102 LEDs
- [ ] Lid servo
- [x] Make the system read-only
- [ ] USB-to-RS232 adapter, if a serial fallback is wanted
- [ ] Decide where paper rolls are changed in the housing
- [ ] Later: clone the git repo onto the board, as a reference

## Parked

Glow-in-the-dark writer as a later text output:
<https://github.com/s-light/magic-glow-printer>

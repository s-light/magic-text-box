# Input Output

## Input

### Keyboard

status: working

full german layout Keyboard
number-pad is locked as number-pad input.

### RFID

status: working

rfid reader - can read a lot of different tags ( i have about 30 tags here)
these can easily be inserted in other devices / cardboard _artifacts_

### rotary

status: currently not build.

rotary encoder with index
round cardboard disc
can be inserted at the top of the box.
(linked to the inside via magnets)
the box knows when the disc is at the _zero-postion_ (index) via a light-barrier or micro-switch.

i think we will combine this with the RFID.
that way the box can also handle different discs and nows what disc is currently present.

## output

### thermal printer

status: working

can print text up to 56 chars per line.
with basic formatting: bold, italic, underline, tall, white on black
also supports the _mystical-world_ font (15 chars per line).

it has ~18mm blank space after every text-block - otherwise the user could not read it.

### sound

status: working

can play recorded sounds

### text-to-speech

status: concept - not tried

can convert text to speech.
all texts that are possible to _pre-render_ should be just audio-files.
on-board real live t2s is slow or sound robotic

### Pixel-Leds

#### Live-Sign

status: working

two times 10 pixels, left and right of the status pixels, with a slow _plasma_ to show _box is alive_
during _standby_ it is very dimm.
during _active usage_ its bright.

#### status

status: working

20 pixels with comets running from the center outward, to show if the current entered keyboard command is

- correct: lights up green
- wrong: lights up red

#### 4 Fairies

status: working

4 pixels to _symbolize_ the Fairies homes.

#### 4x5 Matrix

status: planed HW not build yet

4x5 Pixel LED-Matrix
can be used to match the NumberPad
or just as simple _game-field_

#### Servo / lid

status: concept idea

have a lid that can open if a chapter is solved

#### color-sensor

status: concept idea

have a _drawer_ that can be used to insert colored objects so the box can recognize the colors.
the drawer style would help to fix _ambient-light_ issues

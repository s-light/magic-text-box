"""Rotary encoder with push button (hardware code).

Like the RFID reader, the knob is an input of its own: nothing typed counts as
turning it. Decoder and edge-event reading are taken from the light-desk project
(MIT, same author).

Wiring, header pins: A 29 (PH0), B 31 (PH1), push button 33 (PH2), common 30
(GND). The internal pull-ups are used; never connect 5 V.

Run it alone to check the wiring: python3 game/hardware/knob.py
"""

import datetime
import glob
import os
import queue
import select
import sys
import threading

CHIP = "1c20800.pinctrl"  # the SoC's own pins; offset = 32 * bank + number
A, B, PUSH = 224, 225, 226  # PH0, PH1, PH2: these can report edges
BOUNCE = datetime.timedelta(milliseconds=10)  # of the push button


class Quadrature:
    """A/B levels -> detents (4 valid transitions per detent). Contact bounce
    goes back and forth between two states and cancels itself out."""

    STEPS = {
        (0, 1): 1, (1, 3): 1, (3, 2): 1, (2, 0): 1,
        (1, 0): -1, (3, 1): -1, (2, 3): -1, (0, 2): -1,
    }

    def __init__(self, a, b):
        self.state, self.accum = a << 1 | b, 0

    def update(self, a, b):
        """+1 or -1 when a detent is reached, else 0."""
        state = a << 1 | b
        self.accum += self.STEPS.get((self.state, state), 0)
        self.state = state
        if abs(self.accum) < 4:
            return 0
        step = 1 if self.accum > 0 else -1
        self.accum = 0
        return step


def find_chip():
    import gpiod

    for path in sorted(glob.glob("/dev/gpiochip*")):
        with gpiod.Chip(path) as chip:
            if chip.get_info().label == CHIP:
                return path
    raise OSError(f"no GPIO chip {CHIP}")


class Knob:
    """Reads the knob in the background. fileno() becomes readable when an
    event is waiting: ("turn", 1), ("turn", -1) or ("push", None)."""

    def __init__(self):
        self.events = queue.Queue()
        self.wake_read, self.wake_write = os.pipe()
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def fileno(self):
        return self.wake_read

    def get(self):
        """The next event. Call only when readable."""
        os.read(self.wake_read, 1)
        return self.events.get()

    def _put(self, kind, value=None):
        self.events.put((kind, value))
        os.write(self.wake_write, b".")

    def _run(self):
        try:
            self._read()
        except (ImportError, OSError) as error:
            print(f"knob: {error}", file=sys.stderr)  # the game goes on without it

    def _read(self):
        import gpiod
        from gpiod.line import Bias, Direction, Edge, Value

        # everything switches to GND: active_low makes "active" mean "closed"
        settings = {
            "direction": Direction.INPUT,
            "bias": Bias.PULL_UP,
            "edge_detection": Edge.BOTH,
            "active_low": True,
        }
        config = {
            (A, B): gpiod.LineSettings(**settings),
            PUSH: gpiod.LineSettings(debounce_period=BOUNCE, **settings),
        }
        with gpiod.request_lines(
            find_chip(), consumer="magic-text-box", config=config,
            event_buffer_size=256,
        ) as request:
            levels = {o: int(request.get_value(o) == Value.ACTIVE) for o in (A, B)}
            decoder = Quadrature(levels[A], levels[B])
            while True:
                # one request for all lines: the events come in their order
                for event in request.read_edge_events():
                    active = event.event_type == gpiod.EdgeEvent.Type.RISING_EDGE
                    if event.line_offset == PUSH:
                        if active:
                            self._put("push")
                    else:
                        levels[event.line_offset] = int(active)
                        step = decoder.update(levels[A], levels[B])
                        if step:
                            self._put("turn", step)


def main():
    knob = Knob()
    position = 0
    print("turn or push the knob, Ctrl+C ends")
    try:
        while knob.thread.is_alive():
            if not select.select([knob], [], [], 0.5)[0]:
                continue
            kind, value = knob.get()
            position += value or 0
            print(f"turn {value:+d}, position {position}" if kind == "turn" else "push")
    except KeyboardInterrupt:
        print()


if __name__ == "__main__":
    main()

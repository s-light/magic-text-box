"""RFID reader in the background (hardware code).

The reader's tags are kept apart from the keyboard: nothing typed counts as a
tag, and a tag is never taken as typed text.
"""

import os
import queue
import sys
import threading
import time

from hardware.pn532 import PN532, I2CTransport, PN532Error

ADDRESS = 0x24
POLL_SECONDS = 0.2
LOST_POLLS = 3  # this many empty polls: the tag has been taken away
RETRY_SECONDS = 3


class TagTracker:
    """Reports a tag once, however long it stays on the reader."""

    def __init__(self):
        self.current = None
        self.missed = 0

    def update(self, uid):
        """Feed one poll (UID or None); returns the UID of a new tag, else None."""
        if uid is None:
            self.missed += 1
            if self.missed >= LOST_POLLS:
                self.current = None
            return None
        self.missed = 0
        if uid == self.current:
            return None
        self.current = uid
        return uid


class Reader:
    """Polls the reader. fileno() becomes readable when a tag is waiting."""

    def __init__(self, bus):
        self.bus = bus
        self.tags = queue.Queue()
        self.wake_read, self.wake_write = os.pipe()
        threading.Thread(target=self._run, daemon=True).start()

    def fileno(self):
        return self.wake_read

    def get(self):
        """The next tag, as a hex string. Call only when readable."""
        os.read(self.wake_read, 1)
        return self.tags.get()

    def _run(self):
        tracker = TagTracker()
        failing = False
        while True:
            transport = None
            try:
                transport = I2CTransport(self.bus, ADDRESS)
                reader = PN532(transport)
                reader.setup()
                failing = False
                while True:
                    uid = reader.read_uid()
                    new = tracker.update(uid.hex().upper() if uid else None)
                    if new:
                        self.tags.put(new)
                        os.write(self.wake_write, b".")
                    time.sleep(POLL_SECONDS)
            except (OSError, PN532Error) as error:
                if not failing:  # once, not every few seconds
                    print(f"RFID reader: {error}", file=sys.stderr)
                    failing = True
                time.sleep(RETRY_SECONDS)
            finally:
                if transport:
                    transport.close()

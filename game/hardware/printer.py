"""The receipt printer (hardware code): slips are written in the background.

If MTB_PRINTER names the printer's device, they are printed there, unless the
file NO_PRINT exists (to save paper while testing).
"""

import os
import queue
import threading

# in /tmp: gone after a reboot, so printing cannot stay off by mistake
NO_PRINT = "/tmp/mtb-no-print"
LAST_SECONDS = 5  # longest wait for the printer when the game ends

slips = queue.Queue()
thread = None


def slip(data):
    """Print one slip after the ones before it; the game does not wait."""
    if os.environ.get("MTB_PRINTER") and not os.path.exists(NO_PRINT):
        slips.put(data)


def start():
    global thread
    thread = threading.Thread(target=_run, daemon=True)
    thread.start()


def stop():
    """Let the last slip come out."""
    slips.put(None)
    if thread:
        thread.join(LAST_SECONDS)


def _run():
    """Write the slips to the printer, each one completely. A printer that is
    busy or out of paper only holds up this thread, not the game."""
    while True:
        data = slips.get()
        if data is None:
            return
        try:
            # no O_CREAT: without a printer there is nothing to write to
            fd = os.open(os.environ["MTB_PRINTER"], os.O_WRONLY | os.O_APPEND)
            try:
                while data:
                    data = data[os.write(fd, data) :]
            finally:
                os.close(fd)
        except OSError:
            pass  # the game must go on without it

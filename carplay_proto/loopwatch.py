"""Leave a process whose main loop no longer runs, so that it is relaunched."""
import logging
import os
import threading
import time


class LoopWatchdog:
    """Exit when the main loop has not beaten for `limit` seconds.

    The Bluetooth profile process handles BlueZ signals on its GLib main loop
    while worker threads run the iAP2 link. When the main loop stalls, a lost
    Bluetooth link is never noticed: the worker keeps relaunching the Wi-Fi
    handover for a car that has left, and no new connection can be accepted.
    Nothing in the process can repair that, but its parent relaunches it.

    busy() defers the exit while media is projected: the handover worker is
    an independent unit, yet the car may still use this Bluetooth link.
    """
    def __init__(self, busy=None, limit=90, interval=5, clock=time.monotonic, leave=os._exit):
        self.busy = busy or (lambda: False)
        self.limit, self.interval, self.clock, self.leave = limit, interval, clock, leave
        self.last = clock()
        self.reported = False

    def beat(self):
        self.last = self.clock()
        self.reported = False
        return True

    def check(self):
        stalled = self.clock() - self.last
        if stalled < self.limit:
            return False
        if self.busy():
            if not self.reported:
                self.reported = True
                logging.warning('main loop stalled for %d s; leaving once media projection ends', stalled)
            return False
        logging.error('main loop stalled for %d s; exiting so that the profile process is relaunched', stalled)
        self.leave(1)
        return True

    def start(self):
        def run():
            while True:
                time.sleep(self.interval)
                self.check()
        threading.Thread(target=run, name='loop-watchdog', daemon=True).start()

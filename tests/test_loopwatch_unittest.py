import logging
import unittest
from unittest.mock import Mock

from carplay_proto.loopwatch import LoopWatchdog


class LoopWatchdogTests(unittest.TestCase):
    def setUp(self):
        logging.disable(logging.CRITICAL)
        self.addCleanup(logging.disable, logging.NOTSET)
        self.now = [0.0]
        self.leave = Mock()
        self.busy = [False]
        self.watch = LoopWatchdog(busy=lambda: self.busy[0], limit=90, clock=lambda: self.now[0], leave=self.leave)

    def test_a_beating_loop_is_left_alone(self):
        for _ in range(100):
            self.now[0] += 5
            self.watch.beat()
            self.assertFalse(self.watch.check())
        self.leave.assert_not_called()

    def test_a_stalled_loop_makes_the_process_exit_with_a_failure_status(self):
        self.now[0] = 89
        self.assertFalse(self.watch.check())
        self.now[0] = 90
        self.assertTrue(self.watch.check())
        self.leave.assert_called_once_with(1)

    def test_exit_waits_for_the_end_of_media_projection(self):
        # Seen on a Fiat Scudo: the loop stalled mid-session; the handover
        # retries only became a problem once the car had left.
        self.busy[0] = True
        self.now[0] = 300
        self.assertFalse(self.watch.check())
        self.leave.assert_not_called()
        self.busy[0] = False
        self.assertTrue(self.watch.check())
        self.leave.assert_called_once_with(1)

    def test_a_recovered_loop_cancels_the_pending_exit(self):
        self.busy[0] = True
        self.now[0] = 300
        self.watch.check()
        self.watch.beat()
        self.busy[0] = False
        self.assertFalse(self.watch.check())
        self.leave.assert_not_called()


if __name__ == '__main__':
    unittest.main()

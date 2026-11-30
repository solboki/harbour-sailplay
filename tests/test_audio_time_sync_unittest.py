import struct
import unittest

from carplay_proto.audio import time_sync_packet


class TimeSyncPacketTests(unittest.TestCase):
    def test_layout(self):
        packet = time_sync_packet(100000, 48000, 5 * 1000000000 + 500000000, first=True)
        self.assertEqual(len(packet), 20)
        marker, kind, length, play_now, seconds, fraction, rtp_next = struct.unpack('>BBHIIII', packet)
        self.assertEqual((marker, kind, length), (0x90, 0xd4, 7))
        self.assertEqual((play_now, rtp_next), (52000, 100000))
        self.assertEqual((seconds, fraction), (5, 1 << 31))

    def test_later_packets_and_wraparound(self):
        packet = time_sync_packet(10, 48000, 0)
        self.assertEqual(packet[0], 0x80)
        self.assertEqual(struct.unpack('>I', packet[4:8])[0], (10 - 48000) & 0xffffffff)


if __name__ == '__main__':
    unittest.main()

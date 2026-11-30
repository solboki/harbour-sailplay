import os
import subprocess
import tempfile
import unittest

from carplay_proto import audio


class Result:
    def __init__(self, returncode):
        self.returncode = returncode


class RestorePhoneAudioTests(unittest.TestCase):
    def test_nothing_runs_when_the_capture_cleaned_up(self):
        calls = []
        missing = os.path.join(tempfile.gettempdir(), 'sailplay-no-such-recovery.json')
        self.assertFalse(audio.restore_phone_audio(missing, run=lambda *a, **k: calls.append(a)))
        self.assertEqual(calls, [])

    def test_leftover_recovery_record_is_replayed(self):
        calls = []

        def run(command, **options):
            calls.append((command, options))
            return Result(0)

        with tempfile.NamedTemporaryFile() as record:
            self.assertTrue(audio.restore_phone_audio(record.name, run=run))
        self.assertEqual(len(calls), 1)
        self.assertIn('--restore-routing', calls[0][0][-1])
        self.assertEqual(calls[0][0][:2], ['su', 'defaultuser'])
        self.assertIn('timeout', calls[0][1])

    def test_failure_is_reported_not_raised(self):
        def expired(command, **options):
            raise subprocess.TimeoutExpired(command, options['timeout'])

        with tempfile.NamedTemporaryFile() as record:
            self.assertFalse(audio.restore_phone_audio(record.name, run=expired))
            self.assertFalse(audio.restore_phone_audio(record.name, run=lambda *a, **k: Result(1)))


if __name__ == '__main__':
    unittest.main()

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PULSE_ERROR = "PulseAudio_Initialize: Can't connect to server"

CREATE = """
from ovos_plugin_manager.microphone import OVOSMicrophoneFactory
OVOSMicrophoneFactory.create({"module": "ovos-microphone-plugin-sounddevice"})
"""


class TestPortAudioError(unittest.TestCase):
    def test_factory_error_names_the_cause(self):
        """The factory raises the PortAudio error when sounddevice cannot be imported."""
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "sounddevice.py").write_text(f"raise Exception({PULSE_ERROR!r})\n")
            path = os.pathsep.join(filter(None, [tmp, os.environ.get("PYTHONPATH")]))
            result = subprocess.run(
                [sys.executable, "-c", CREATE],
                env={**os.environ, "PYTHONPATH": path},
                capture_output=True,
                text=True,
                check=False,
            )
        self.assertNotEqual(result.returncode, 0)
        error = result.stderr.strip().splitlines()[-1]
        self.assertTrue(error.startswith("RuntimeError: sounddevice cannot start PortAudio"), error)
        self.assertIn(PULSE_ERROR, error)


if __name__ == "__main__":
    unittest.main()

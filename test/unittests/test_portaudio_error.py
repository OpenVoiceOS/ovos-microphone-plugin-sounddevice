import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PULSE_ERROR = "PulseAudio_Initialize: Can't connect to server"

# Fails on import until the file "server" exists beside it.
SOUNDDEVICE = f"""
from pathlib import Path
if not Path(__file__).with_name("server").exists():
    raise Exception({PULSE_ERROR!r})
def query_devices():
    return [{{"name": "Mic", "max_input_channels": 1}}]
"""

CREATE = """
from ovos_plugin_manager.microphone import OVOSMicrophoneFactory
OVOSMicrophoneFactory.create({"module": "ovos-microphone-plugin-sounddevice"})
"""

LIST_DEVICES = """
from ovos_microphone_plugin_sounddevice import SoundDeviceMicrophone
SoundDeviceMicrophone.list_input_devices()
"""

CREATE_AFTER_FAILURE = """
from pathlib import Path
import sys
from ovos_plugin_manager.microphone import OVOSMicrophoneFactory
config = {"module": "ovos-microphone-plugin-sounddevice"}
try:
    OVOSMicrophoneFactory.create(config)
except RuntimeError:
    print("first create failed")
Path(sys.argv[1], "server").touch()
mic = OVOSMicrophoneFactory.create(config)
print(type(mic).__name__, mic.list_input_devices())
"""


class TestPortAudioError(unittest.TestCase):
    def run_script(self, script):
        """Run a script in a new process where sounddevice cannot start PortAudio."""
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "sounddevice.py").write_text(SOUNDDEVICE)
            path = os.pathsep.join(filter(None, [tmp, os.environ.get("PYTHONPATH")]))
            return subprocess.run(
                [sys.executable, "-c", script, tmp],
                env={**os.environ, "PYTHONPATH": path},
                capture_output=True,
                text=True,
                check=False,
            )

    def assert_names_the_cause(self, result):
        self.assertNotEqual(result.returncode, 0)
        error = result.stderr.strip().splitlines()[-1]
        self.assertTrue(error.startswith("RuntimeError: sounddevice cannot start PortAudio"), error)
        self.assertIn(PULSE_ERROR, error)

    def test_factory_error_names_the_cause(self):
        self.assert_names_the_cause(self.run_script(CREATE))

    def test_list_input_devices_error_names_the_cause(self):
        self.assert_names_the_cause(self.run_script(LIST_DEVICES))

    def test_create_succeeds_after_portaudio_becomes_available(self):
        result = self.run_script(CREATE_AFTER_FAILURE)
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = result.stdout.strip().splitlines()
        self.assertIn("first create failed", lines)
        self.assertEqual(
            lines[-1],
            "SoundDeviceMicrophone [(0, {'name': 'Mic', 'max_input_channels': 1})]",
        )


if __name__ == "__main__":
    unittest.main()

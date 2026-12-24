# ovos-microphone-plugin-sounddevice
<!-- agent-hint
covers: what the plugin does, its install, its configuration block, its main keys and one Python example
source: ovos_microphone_plugin_sounddevice/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) microphone plugin records audio for the listener. It uses [python-sounddevice](https://github.com/spatialaudio/python-sounddevice/), which calls the [PortAudio](http://www.portaudio.com/) audio library.

The plugin opens the input device that you name. When the device rejects a setting, the plugin tries other settings and converts the audio.

## Install

```bash
uv pip install --prerelease=allow ovos-microphone-plugin-sounddevice
```

The `--prerelease=allow` flag is necessary because release 0.0.2 does not have most of the keys on these pages.

Run the command in the environment that runs the OVOS listener. The plugin also needs the PortAudio library. On Debian and Ubuntu the package is `libportaudio2`.

## Configuration

Add this block to `mycroft.conf`, then restart the listener.

```json
{
  "listener": {
    "microphone": {
      "module": "ovos-microphone-plugin-sounddevice",
      "ovos-microphone-plugin-sounddevice": {}
    }
  }
}
```

These are the keys that you are most likely to change. They go in the `ovos-microphone-plugin-sounddevice` block.

| Key | Default | Effect |
| :--- | :--- | :--- |
| `device` | `"default"` | The input device, as a name, a pattern or an index. |
| `multiplier` | `1.0` | Software gain on the audio. |
| `latency` | `"low"` | The latency that the plugin asks PortAudio for. |
| `blocksize` | `null` | Frames in each PortAudio callback. |
| `timeout` | `5.0` | Seconds that one read waits for audio. |

[Configuration](docs/configuration.md) lists all keys and shows how to select a device.

The default OVOS configuration selects `ovos-microphone-plugin-alsa`. That configuration names this plugin as the fallback of the ALSA plugin. It names `ovos-microphone-plugin-pyaudio` as the fallback of this plugin.

## Example

This script records about five seconds into `capture.wav`.

```python
import wave

from ovos_microphone_plugin_sounddevice import SoundDeviceMicrophone

mic = SoundDeviceMicrophone()
mic.start()
try:
    with wave.open("capture.wav", "wb") as wav:
        wav.setnchannels(mic.sample_channels)
        wav.setsampwidth(mic.sample_width)
        wav.setframerate(mic.sample_rate)
        for _ in range(40):
            chunk = mic.read_chunk()
            if chunk is not None:
                wav.writeframes(chunk)
finally:
    mic.stop()
```

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Configuration](docs/configuration.md) | All keys, device selection and the fallback plugin. |
| [Audio capture](docs/capture.md) | How the plugin opens the device and converts the audio. |
| [Use from Python](docs/python.md) | Device lists and the class methods. |
| [Troubleshooting](docs/troubleshooting.md) | PortAudio errors and log messages. |
| [OVOS technical manual: microphone plugins](https://openvoiceos.github.io/beta-technical-manual/mic-plugins/) | The other microphone plugins of OVOS. |

## Related projects

- [OpenVoiceOS/ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager) loads this plugin.
- [OpenVoiceOS/ovos-dinkum-listener](https://github.com/OpenVoiceOS/ovos-dinkum-listener) reads audio from microphone plugins.
- [spatialaudio/python-sounddevice](https://github.com/spatialaudio/python-sounddevice/) is the audio library under this plugin.

## Credits

Gaëtan Trellu (goldyfruit) is the author that `pyproject.toml` names.

## License

Apache-2.0. See [LICENSE](LICENSE).

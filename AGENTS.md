# ovos-microphone-plugin-sounddevice

An OVOS microphone plugin (`opm.microphone`) that records audio with python-sounddevice (PortAudio). The listener reads chunks of audio bytes from it.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_microphone_plugin_sounddevice/__init__.py` | All the code: the `SoundDeviceMicrophone` dataclass and the device lookup. |
| `ovos_microphone_plugin_sounddevice/version.py` | Version. The release workflows write it. |
| `pyproject.toml` | Metadata, dependencies and the entry point. |
| `test/unittests/test_microphone.py` | Device selection, stream settings, gain, queue and channels, with a mocked PortAudio. |
| `test/unittests/test_portaudio_error.py` | Behaviour when `sounddevice` cannot start PortAudio. |
| `docs/` | User pages. `docs/check_examples.py` compares their tables with the source. |

## Test and lint

The tests import the real `sounddevice`, so they need the PortAudio library (`libportaudio2`). On Ubuntu 26.04 they also need a PulseAudio server: `pulseaudio --start --exit-idle-time=-1`.

```bash
uv venv .venv
uv pip install --python .venv/bin/python --prerelease=allow -e . pytest   # .github/workflows/build_tests.yml
.venv/bin/pytest test
ruff check .                                                             # .github/workflows/lint.yml
python3 docs/check_examples.py
```

`.github/workflows/coverage.yml` runs the same tests with coverage. `.github/workflows/opm-check.yml` checks that ovos-plugin-manager finds the plugin and checks its interface.

## Rules that the tests enforce

- The factory error and the `list_input_devices()` error start with `sounddevice cannot start PortAudio` and hold the original error.
- A failed import of `sounddevice` is tried again at the next creation.
- A configured `device` of `0` stays `0`.
- `stop()` clears the stream, the buffer and the queue, also when `close()` raises.
- A full queue drops the oldest chunk.
- A Core Audio device gets `CoreAudioSettings`.
- When the device rejects `sample_rate`, the stream uses the default rate of the device.
- For 16-bit audio, the plugin applies the gain with and without `audioop`.

## Conventions

- `audioop` is optional. Keep each conversion path usable without it, or log a warning.
- A new dataclass field is a new configuration key. Add it to `docs/configuration.md`.
- Do not edit `version.py`.

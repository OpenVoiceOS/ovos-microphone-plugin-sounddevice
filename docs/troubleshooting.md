# Troubleshooting
<!-- agent-hint
covers: PortAudio start errors, exceptions and log messages
source: ovos_microphone_plugin_sounddevice/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: configuration.md
-->

This page tells you the cause of the errors and warnings in the tables below.

## PortAudio cannot start

The plugin raises `sounddevice cannot start PortAudio` when it cannot import `sounddevice`. The message includes the original error. These are two usual causes:

- The PortAudio library is not installed. On Debian and Ubuntu, install `libportaudio2`.
- PortAudio cannot connect to a PulseAudio server. On Ubuntu 26.04, `libportaudio2` needs a server, also for an ALSA device.

For the second cause, start a PulseAudio server for the user that runs the listener. The CI of this repository uses this command:

```bash
pulseaudio --start --exit-idle-time=-1
```

As an alternative, select `ovos-microphone-plugin-alsa`.

After you correct the cause, restart the listener. The plugin tries PortAudio again each time you create a microphone or list the devices.

The module of the plugin loads also when PortAudio cannot start. Thus the error occurs when the listener creates the microphone. ovos-plugin-manager logs `The selected microphone plugin could not be loaded.` and can load the [fallback plugin](configuration.md#fallback-plugin). If the listener records with another microphone plugin, look for this line in the log.

## Exceptions

| Message | Cause |
| :--- | :--- |
| `sounddevice cannot start PortAudio: <cause>` | See the section above. |
| `Selected input device does not support capture` | The selected device has no input channel. |
| `Unsupported sample width: <width>` | `sample_width` is not 1, 2, 3 or 4. |
| `sample_width, sample_channels, and chunk_size must be > 0` | `chunk_size`, `sample_width` or `sample_channels` is zero or less. With the default `blocksize`, a `sample_width` or `sample_channels` of zero gives a `ZeroDivisionError` when the microphone is created. |
| `chunk_size must be divisible by frame size` | `chunk_size` is not a multiple of `sample_width` times `sample_channels`. |
| `Already started` | A second call to `start()` without a call to `stop()`. |
| `Not running` | A call to `read_chunk()` before `start()` or after `stop()`. |

## Log messages

| Message | Meaning |
| :--- | :--- |
| `Input device '<name>' not found. Using default input.` | No input device matches `device`. |
| `Invalid device regex, skipping regex lookup: <value>` | The `device` value matches no name and is not a valid pattern. |
| `Requested channels=<n> but device only supports <n> input channels. Falling back.` | The plugin opens fewer channels than `sample_channels`. |
| `Input stream opened at <rate>Hz and will be resampled to <rate>Hz` | The device did not accept `sample_rate`. |
| `Input stream opened with <n> channels and will be converted to <n>` | The device has fewer channels than `sample_channels`. |
| `No resampler backend available (sample_width=<n>, channels=<n>).` | The audio stays at the rate of the device. Set `sample_width` to 2 and `sample_channels` to 1. |
| `Unsupported channel conversion capture=<n> target=<n>. Keeping raw data.` | The audio keeps the channels of the device. Set `sample_channels` to 1. |
| `Software channel upmix unsupported for sample_width=<n>` | The audio keeps the channels of the device. Set `sample_width` to 1, 2 or 4. |
| `Failed to build CoreAudio settings. Using defaults.` | macOS only. The plugin opens the device without `CoreAudioSettings`. |
| `Gain multiplier requires sample_width in [1, 2, 4] without audioop` | The plugin does not apply `multiplier`. |
| `Input stream status: <status>` | PortAudio reports a stream condition, such as lost input. |

---
[← Prev](python.md) · [Home](index.md)

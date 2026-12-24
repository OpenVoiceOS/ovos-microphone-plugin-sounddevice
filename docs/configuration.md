# Configuration
<!-- agent-hint
covers: the configuration block, all keys and defaults, device selection and the fallback plugin
source: ovos_microphone_plugin_sounddevice/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: capture.md
-->

This page lists the keys that the plugin accepts and tells you how to select an input device.

## Where the keys go

The `module` key selects the plugin. The block with the same name holds the keys of the plugin.

```json
{
  "listener": {
    "microphone": {
      "module": "ovos-microphone-plugin-sounddevice",
      "ovos-microphone-plugin-sounddevice": {
        "device": "Built-in Microphone",
        "multiplier": 1.0
      }
    }
  }
}
```

ovos-plugin-manager gives each key of the block to the plugin. A key that is not on this page stops the creation of the microphone. The exception is `fallback_module`.

## Keys of the plugin

| Key | Default | Effect |
| :--- | :--- | :--- |
| `device` | `"default"` | The input device. See [Device selection](#device-selection). |
| `timeout` | `5.0` | Seconds that one read waits for audio before it returns no chunk. |
| `multiplier` | `1.0` | Software gain. The result stays in the range of the sample width. |
| `latency` | `"low"` | The `latency` value for PortAudio: `"low"`, `"high"` or a number of seconds. |
| `blocksize` | `null` | Frames in each PortAudio callback. With `null`, the value is the frames in one chunk, at most 1024. With `0`, PortAudio selects the size. |
| `queue_maxsize` | `8` | Chunks that wait for the listener. When the queue is full, the oldest chunk goes away. |
| `use_coreaudio_settings` | `true` | macOS only. Use `CoreAudioSettings` of sounddevice for a CoreAudio device. |
| `coreaudio_conversion_quality` | `"max"` | macOS only. The `conversion_quality` of `CoreAudioSettings`. |
| `coreaudio_change_device_parameters` | `false` | macOS only. The `change_device_parameters` of `CoreAudioSettings`. |
| `coreaudio_fail_if_conversion_required` | `false` | macOS only. The `fail_if_conversion_required` of `CoreAudioSettings`. |
| `auto_sample_rate_fallback` | `true` | Also try the default sample rate of the device. |
| `auto_channel_fallback` | `true` | Use fewer channels when the device has fewer than `sample_channels`. |
| `auto_latency_fallback` | `true` | When `latency` is a string, also try `"high"` and the default of python-sounddevice. |

## Audio format keys

These keys come from the `Microphone` class of ovos-plugin-manager. They set the format of the chunks that the plugin gives to the listener.

| Key | Default | Effect |
| :--- | :--- | :--- |
| `sample_rate` | `16000` | Sample rate in Hz. |
| `sample_width` | `2` | Bytes in each sample. The plugin accepts 1, 2, 3 or 4. |
| `sample_channels` | `1` | Number of channels. |
| `chunk_size` | `4096` | Bytes in each chunk. The value must be a multiple of `sample_width` times `sample_channels`. |

## Device selection

| Value of `device` | The plugin uses |
| :--- | :--- |
| `"default"` or `""` | The default input device of PortAudio. |
| `0` or `"0"` | The device with that PortAudio index. |
| `"Built-in Microphone"` | The first input device with that name, without regard to case. |
| `"Built-in"` | The first input device with that text in its name. |
| `"regex:^MacBook.*Microphone"` | The first input device whose name matches the pattern, without regard to case. |

The plugin uses an index as it is. An index that is not an input device makes the start of the capture fail. For a name or a pattern, the plugin tries an exact name first, then a part of a name, then a regular expression. The `regex:` prefix is optional. When no input device matches the name or the pattern, the plugin logs a warning and uses the default input device.

To see the names and indexes of the input devices, see [Use from Python](python.md).

When the block of this plugin has no `device` key, the plugin looks for a value in this order:

1. `device` in the block of the module that `listener.microphone.module` names.
2. `listener.device`.
3. `"default"`.

The first step matters when `listener.microphone.module` names a different plugin, for example when this plugin is its fallback. The plugin then reads the `device` value of that other plugin. To prevent this, set `device` in the block of this plugin.

## Fallback plugin

`fallback_module` is a key of ovos-plugin-manager, not of this plugin. It names the plugin to load when ovos-plugin-manager cannot create this one. The default OVOS configuration sets it to `ovos-microphone-plugin-pyaudio`.

```json
{
  "listener": {
    "microphone": {
      "module": "ovos-microphone-plugin-sounddevice",
      "ovos-microphone-plugin-sounddevice": {
        "fallback_module": "ovos-microphone-plugin-alsa"
      }
    }
  }
}
```

The fallback applies only to a failure at creation, such as a PortAudio error. It does not apply when the device fails to open at the start of the capture.

---
[Home](index.md) · [Next →](capture.md)

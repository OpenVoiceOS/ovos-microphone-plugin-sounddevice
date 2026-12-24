# Audio capture
<!-- agent-hint
covers: the order of the stream settings, CoreAudio settings, audio conversion and the chunk queue
source: ovos_microphone_plugin_sounddevice/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: configuration.md, troubleshooting.md
-->

This page tells you how the plugin opens an input device and what it does to the audio.

```mermaid
flowchart LR
    D[Input device] --> C[Convert channels]
    C --> R[Resample]
    R --> G[Apply gain]
    G --> B[Cut into chunks]
    B --> Q[Queue]
    Q --> L[read_chunk]
```

## Open the device

At the start of the capture, the plugin makes a list of stream settings. It uses the first settings that PortAudio accepts. The list changes these values:

1. The sample rate: `sample_rate`, then the default rate of the device.
2. The block size: `blocksize`, then `0`.
3. The latency: `latency`, then `"high"`, then the default of python-sounddevice, which is also `"high"`.

`auto_sample_rate_fallback` and `auto_latency_fallback` control the extra rate and latency values. When PortAudio rejects all settings, the start of the capture fails with the last error.

When the device has fewer input channels than `sample_channels`, the plugin opens all the channels of the device. `auto_channel_fallback` controls this.

## macOS

On macOS, the plugin adds `CoreAudioSettings` when the device belongs to the Core Audio host API. The four `coreaudio` [keys](configuration.md) control these settings. When PortAudio rejects a stream with these settings, the plugin tries the same stream without them.

## Convert the audio

The plugin converts the audio to the format that the [configuration](configuration.md) sets.

- **Channels.** When the device gives one channel and `sample_channels` is more than 1, the plugin copies the channel. This works for a `sample_width` of 1, 2 or 4. In other cases of a channel difference, the audio stays as it is.
- **Sample rate.** When the stream rate is not `sample_rate`, the plugin resamples the audio. It uses the `audioop` module of Python.
- **Gain.** The plugin multiplies each sample by `multiplier`.

Python 3.13 and higher does not include the `audioop` module. Without that module, the plugin resamples only 16-bit mono audio, with linear interpolation. It does not resample other formats, and it logs a warning. Without that module, the gain works only for a `sample_width` of 1, 2 or 4.

## Chunks and the queue

The plugin cuts the audio into chunks of `chunk_size` bytes. A queue holds at most `queue_maxsize` chunks. When the queue is full, the plugin removes the oldest chunk and keeps the newest audio. With the default values, the queue holds about one second of audio.

---
[← Prev](configuration.md) · [Home](index.md) · [Next →](python.md)

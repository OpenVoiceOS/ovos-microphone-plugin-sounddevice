# Use from Python
<!-- agent-hint
covers: device lists, the class methods and creation through ovos-plugin-manager
source: ovos_microphone_plugin_sounddevice/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: configuration.md
-->

This page shows how to find an input device and use the class in your own program. The [README](../README.md) has a script that records a WAV file.

## List the input devices

```python
from ovos_microphone_plugin_sounddevice import SoundDeviceMicrophone

for index, device in SoundDeviceMicrophone.list_input_devices():
    print(index, device["name"])
```

To test a name or a pattern for the `device` key, call `find_input_device`. It returns a device index. It returns `None` for the default device, and also when no device matches. It returns an index as it is, without a check that the device exists.

```python
from ovos_microphone_plugin_sounddevice import SoundDeviceMicrophone

print(SoundDeviceMicrophone.find_input_device("regex:usb"))
```

## Create the microphone

The class accepts each [configuration key](configuration.md) as an argument.

```python
from ovos_microphone_plugin_sounddevice import SoundDeviceMicrophone

mic = SoundDeviceMicrophone(device="usb", multiplier=1.5)
```

When you create the class directly, it reads only the `device` value from the OVOS configuration. Give the other keys as arguments.

You can also create the plugin through ovos-plugin-manager.

```python
from ovos_plugin_manager.microphone import OVOSMicrophoneFactory

mic = OVOSMicrophoneFactory.create({"module": "ovos-microphone-plugin-sounddevice"})
```

## Methods

| Method | What it does |
| :--- | :--- |
| `start()` | Opens the input device and starts the capture. |
| `read_chunk()` | Returns one chunk of audio bytes, or `None` after `timeout` seconds without a chunk. |
| `stop()` | Stops the capture, closes the device and empties the queue. |
| `list_input_devices()` | Returns the index and the PortAudio data of each device with an input channel. |
| `find_input_device(device_name)` | Returns the index of the device that a name, pattern or index selects. |

---
[← Prev](capture.md) · [Home](index.md) · [Next →](troubleshooting.md)

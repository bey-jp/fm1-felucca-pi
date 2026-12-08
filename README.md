# Flashing Felucca custom firmware to the M-VAVE FM-1 from a Raspberry Pi

**English** | [日本語](README.ja.md)

A record of flashing the open-source custom firmware **[Felucca](https://github.com/hugelton/Felucca)** onto the **M-VAVE FM-1** FM synth —
without a browser, **from the terminal of a Raspberry Pi 5 that runs Home Assistant**.
It also covers the problem I ran into along the way — the FM-1 dropping off USB every few minutes — its cause (Home Assistant's audio container), and the fix.
Bonus: Home Assistant plays a rain melody on the FM-1 when it starts raining.

[![Video: flashing Felucca and a rain melody from Home Assistant](https://img.youtube.com/vi/_uT9JcVyiSU/hqdefault.jpg)](https://youtu.be/_uT9JcVyiSU)

Video (Japanese narration, English subtitles — turn on CC): https://youtu.be/_uT9JcVyiSU

> ⚠️ Flashing firmware is at your own risk. Felucca is not official M-VAVE software.

> 🤖 **Let an AI do it**: ask an AI that can run commands (Claude Code, Codex CLI, Gemini CLI, etc.):
> "Read https://github.com/bey-jp/fm1-felucca-pi/blob/main/AI_INSTRUCTIONS.en.md and follow it to install Felucca on my FM-1."
> Apart from plugging things in and answering its questions, the AI does the work → [AI_INSTRUCTIONS.en.md](AI_INSTRUCTIONS.en.md)
> Chat AIs like ChatGPT or Gemini work too: they guide you one command at a time (you run the commands and paste the results).

## FM-1 custom firmware (as of November 2026)

| Name | Type | Price | What it does |
|---|---|---|---|
| Official V15 / V16 | M-VAVE official (closed) | Free | Updates to the stock firmware |
| [FM1 Open](https://github.com/m-vave/fm1_open) | M-VAVE's official open-source version | Free | 8-track sequencer, FM + samples + 303/808/PSG, browser Workbench |
| **[Felucca](https://github.com/hugelton/Felucca)** | Community, open source (GPL-3.0) | Free | 13 engines, 4 tracks × 64 steps, parameter locks, arpeggiator, LFO, web editor |
| Baud Girl FM-1+VA | Community | Free | VA engine + multimode filter, 303-style sequencer |
| Groove OS | Community (closed) | $29 | 8-track groovebox, Perform mode |
| Hortator / JIANT FM / GR!MM | Felucca forks, etc. | Free | Drum machine conversions, etc. (beta) |

Why Felucca: free, open source, actively updated; the installer has a "Return to official V15" button, and the wiki explains how to recover from a bricked unit.

## Hardware notes

- SoC: JieLi AC791N / WL82 (6-operator FM derived from Dexed)
- USB: class-compliant USB MIDI in/out + USB audio (2 ch / 24 bit / 44.1 kHz). No extra drivers needed on Linux
- `lsusb`: stock firmware is `4c4a:c755 Jieli Technology USB Composite Device`; with Felucca it's `1209:0001` (product `Felucca`, ALSA name `Felucca`). Felucca also exposes a USB serial port (ttyACM)
- It has Bluetooth, but Felucca doesn't support BLE MIDI (and doesn't plan to)
- No Wi-Fi

## Messages

The scripts in this repository print messages in English, or in Japanese when the system language is Japanese (`LANG=ja_JP...`).

## Flashing (Raspberry Pi / Linux)

Besides the browser installer (Chrome / Edge, https://hugelton.github.io/Felucca ), Felucca has a terminal installer, `tools/fm1_install.py`,
that does the same thing over **USB MIDI SysEx**. With it, you can flash from nothing but the Pi's terminal.

### 1. Get the files

```sh
pip install mido python-rtmidi      # on Raspberry Pi OS, python3-rtmidi from apt also works
mkdir -p ~/fm1 && cd ~/fm1
curl -LO https://raw.githubusercontent.com/hugelton/Felucca/main/tools/fm1_install.py
curl -LO https://github.com/hugelton/Felucca/releases/download/v1.8.3/felucca-1.8.3.fwsc
sha256sum felucca-1.8.3.fwsc
# 49af224db01eb1132b1f80b68788b62d949a8d2dae3b0ce10838c50bd43e34ec (published value for 1.8.3)
```

Check [Releases](https://github.com/hugelton/Felucca/releases) for the latest version.

### 2. Make sure USB doesn't drop (important)

Losing USB in the middle of a flash is dangerous. **When connected to a Pi running Home Assistant OS / Supervised**,
HA's audio container `hassio_audio` (PulseAudio) kept both playback and recording of the FM-1's audio open,
and the FM-1 **disconnected and reconnected from USB every few minutes to 25 minutes** (through a hub or plugged in directly, and with a different cable).

```sh
sh scripts/fm1_audio_off.sh      # set the FM-1's audio profile to off (MIDI keeps working)
sh scripts/fm1_watch_usb.sh 20   # watch for 20 minutes and make sure it doesn't drop
```

With the audio off, it didn't drop once in 20 minutes. Replugging the FM-1 undoes the setting, so run it right before flashing.

**Turn it off automatically every time (if the FM-1 stays plugged in)**: a udev rule and a systemd service that set it to off whenever the FM-1's sound card appears.

```sh
sudo cp scripts/fm1_audio_off.sh /usr/local/bin/
sudo cp system/99-fm1-audio-off.rules /etc/udev/rules.d/
sudo cp system/fm1-audio-off.service /etc/systemd/system/
sudo systemctl daemon-reload && sudo udevadm control --reload
```

Installing Felucca changes the USB ID from `4c4a:c755` (Jieli) to `1209:0001` (product `Felucca`), so the rule covers both.

### 3. Read the device info (no writing)

```sh
python3 -P fm1_install.py --info --port "USB Composite"
# FM-1_014  [running]  port: USB Composite Device:USB Composite Device MIDI 1 28:0
```

### 4. Flash

```sh
python3 -P fm1_install.py felucca-1.8.3.fwsc --port "USB Composite"
# package: FM-1_918  (felucca-1.8.3.fwsc)
# device:  FM-1_014  (...)
# Install? Do not unplug the FM-1 while writing. [y/N] y
# writing 100%
# restarting
# done: the FM-1 runs FM-1_918
```

It takes a few minutes. If it gets interrupted, run the same command again and it finishes the job.

### Gotchas

- **Don't use `python3 -I`**: `-I` skips the user site (`~/.local`), so mido installed with `pip install --user` isn't found. `-P` (don't add the script's folder to the import path) is fine
- **Don't put `!` in front in the terminal**: in bash, `!` negates the exit code. With `! cd … && python3 …`, python never runs
- **Don't unplug the whole USB hub**: if a Zigbee dongle shares the hub, unplugging stops HA's Zigbee (Zigbee2MQTT). Even after plugging back in, it may end up unusable with `can't set config #1, error -32` → I recovered with `echo 1 | sudo tee /sys/bus/usb/devices/<path>/bConfigurationValue` and restarted Zigbee2MQTT

## Going back to the stock firmware

- "Return to official V15" in the browser installer (it backs up your work data first)
- Or M-VAVE's official updater (Felucca projects and the FM6 voice bank are lost)
- With the terminal installer, an unmodified `FM-1.fwsc` (V15 / V16) from M-VAVE also works: `python3 -P fm1_install.py FM-1.fwsc`
- Black screen after a failed flash: if the PC shows `WL80UBOOT` (4C4A:8057), the chip is in its built-in boot mode. Run the installer again. If that fails, use [FM-1-Transporter](https://github.com/kurogedelic/FM-1-transporter) (writes directly over the USB lines with a XIAO RP2040)

### Backing up your own patches

I couldn't find a way to export the stock firmware's user patches over USB (it doesn't answer the DX7-style dump request `F0 43 20 09 F7`).
The Felucca installer's backup only covers data while Felucca is running. For patches you can't afford to lose, take photos or video of the parameter screens.

## MIDI output, measured (groundwork for Home Assistant)

I used `aseqdump` to see what the FM-1 sends over USB MIDI.

| | Stock (FM-1_014) | Felucca 1.8.3 |
|---|---|---|
| Keys | Note on/off on ch 1 (velocity fixed at 90) | Note on/off on **the selected track's channel** (velocity 100) |
| Knobs 1-4 | Nothing | Nothing (CC is receive-only) |
| Buttons | Nothing | Nothing |

The Pi → FM-1 direction (sending notes to play) works with both.
To use the FM-1 as a control panel for HA, use the keys; with Felucca, "track (channel) × key" gives you lots of buttons to assign.

```sh
aconnect -l                                         # the FM-1's port number (e.g. 28:0)
stdbuf -oL aseqdump -p 28:0                         # show incoming messages (stdbuf is needed when piping)
amidi -p hw:3,0,0 -S '90 3C 7F'; amidi -p hw:3,0,0 -S '80 3C 00'   # play a C
```

## Playing the FM-1 from Home Assistant (rain melody)

When the rain sensor triggers, the FM-1 plays a "rain melody". The key LEDs light up along with the notes (Felucca lights the LEDs for notes coming in over MIDI).

```
rain sensor ──▶ HA automation ──rest_command──▶ fm1_server.py (127.0.0.1:5002) ──USB MIDI──▶ FM-1
```

| File | What it is |
|---|---|
| `fm1_play.py` | Sends a melody to the FM-1. `python3 fm1_play.py rain`; change length and tempo with `--gate` / `--bpm`; `--export` writes .mid |
| `fm1_server.py` | HTTP server called by HA. `POST /play {"melody":"rain"}` (202 started / 409 already playing / 503 no FM-1), `GET /status` |
| `melodies/melodies.json` | Melodies (lists of `[note name, beats, velocity]`): rain (light drizzle) and morning (morning alarm) |
| `melodies/*.wav` | Previews (simple FM synthesis; not the real FM-1 tone). Rebuild with `render_wav.py` |
| `system/fm1-server.service` | For systemd (adjust the paths and user to your system) |
| `ha/ha_example.yaml` | Example HA rest_command and automation |

```sh
sudo mkdir -p /opt/fm1-felucca-pi && sudo cp -r fm1_play.py fm1_server.py melodies /opt/fm1-felucca-pi/
sudo cp system/fm1-server.service /etc/systemd/system/   # check User= and the paths
sudo systemctl daemon-reload && sudo systemctl enable --now fm1-server
curl http://127.0.0.1:5002/status
```

- LEDs: if a note is too short (0.1 s or less), the LED only flickers. rain uses 60 bpm and gate 0.95
- The rain melody and the morning alarm are original compositions (use them under this repository's LICENSE)

## Links

- Felucca: https://github.com/hugelton/Felucca (wiki: Installation / Troubleshooting)
- FM1 Open (M-VAVE): https://github.com/m-vave/fm1_open
- Blog post (Japanese): https://bey.jp/?p=119551

## License

The scripts and documents in this repository are MIT. Felucca itself and its installer are GPL-3.0 (not included in this repository).

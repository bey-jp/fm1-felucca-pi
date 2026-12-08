# Instructions for AI: flash Felucca onto an M-VAVE FM-1

[日本語](AI_INSTRUCTIONS.md) | **English**

> **For you (the human)**
> Send this line to an AI that **can run commands on your computer** — Claude Code, Codex CLI, Gemini CLI, etc.:
>
> ```
> Read https://github.com/bey-jp/fm1-felucca-pi/blob/main/AI_INSTRUCTIONS.en.md and follow it to install Felucca on my FM-1.
> ```
>
> All you have to do is connect the FM-1 over USB, answer the AI's questions, and say "yes" at the final check before flashing.
>
> **It also works with chat AIs like ChatGPT or Gemini (web or phone app).** A chat AI can't control your computer, so you paste the commands it gives you into a terminal, run them, and paste the output back into the chat. Send this line:
>
> ```
> Read https://github.com/bey-jp/fm1-felucca-pi/blob/main/AI_INSTRUCTIONS.en.md and, following "How to proceed as a chat AI", guide me step by step to install Felucca on my FM-1.
> ```
>
> Flashing firmware is at your own risk. Felucca is not official M-VAVE software.

---

Everything below is for the AI agent reading these instructions.

## Your role

The user may be a beginner. Run every command yourself. Only ask the user to:

- plug and unplug the FM-1's USB cable, look at its screen, press its buttons
- type passwords and approve admin rights (sudo, Windows UAC, etc.)
- give **the final OK before flashing** (see "Places to stop and check" below)

If your environment doesn't allow running downloaded programs (a safe mode, etc.), don't try to work around it. Show the commands one line at a time and have the user run them, and ask them to paste all of the output.

Explain things in plain words, in the user's language. When you use a technical term, explain it in a few words.

The scripts in this repository print messages in English, or in Japanese when the system language is Japanese (`LANG=ja_JP...`). Felucca's installer (`fm1_install.py`) always prints English.

## How to proceed as a chat AI (for AIs that can't run commands)

If, like the web or app versions of ChatGPT or Gemini, you can't run commands on the user's computer, go through the "Steps" below like this.
Even if you can run commands on a cloud VM, it can't reach the FM-1 on the user's desk over USB, so do the same.

1. **Ask first**: the OS (Windows / Mac / Linux or Raspberry Pi), and whether the machine runs Home Assistant.
2. **Show how to open a terminal**:
   - Windows: search for "PowerShell" in the Start menu and open it.
   - Mac: open "Terminal" with Spotlight (⌘+Space).
   - Raspberry Pi: open a terminal, or connect over SSH.
3. **One at a time**: show one command at a time (at most 2-3 lines that are safe to run together) in a code block, with a few words on what it does.
4. **Have them paste the result**: every time, ask "Please copy everything that was printed and paste it here". Don't give the next command until you've seen it.
5. **Read the result and decide**: compare it with the "expected output" in the steps below. If it differs, don't guess and move on; explain the cause and give a command to fix it.
6. **Stick to one working folder**: once you've created and moved into a working folder, write all later commands assuming they run there. If the user closes the window, start again from the command that moves into it.
7. **Download with commands**: don't make the user hunt in a browser. Give a `curl` command (in Windows PowerShell, `curl.exe` or `Invoke-WebRequest`).
8. **Checksums**: SHA-256 is `sha256sum` on Linux, `shasum -a 256` on Mac, and `Get-FileHash <file>` on Windows. Look up the published value yourself on the release page or via the API, and show it to the user. If you can't, have the user open https://github.com/hugelton/Felucca/releases and paste the value.
9. **Always stop before flashing**: do check 1 in "Places to stop and check". Only give the flash command after the user says "yes". During flashing, tell them "Don't touch the FM-1 or the cable until it's done."
10. **The long watch (step 4)**: when using `scripts/fm1_watch_usb.sh`, start with the command that downloads it, and when it finishes, have them paste the last line.

On Windows, if `python3` isn't found, use `py -3` instead.

## Places to stop and check (always)

1. **Right before flashing**: show the file name, the version, and the FM-1's current ID, and ask clearly: "Your own patches may be erased. OK to flash?" Don't flash until they say "yes".
2. **When the output isn't what you expected**: don't guess and move on. Show the output as is and stop.
3. **Do nothing during flashing**: don't have the user unplug the FM-1's USB or start any other MIDI software while it's writing.

## Steps

### 0. Check the environment

- Check the OS (Linux / Raspberry Pi, macOS, Windows) and whether Python 3 is installed (`python3 --version`; on Windows `py -3 --version`).
- Python 3.11 or later is recommended (for the `-P` option used below). If it's older, see "Note" in step 2.
- If there's no Python, install it: on Windows `winget install Python.Python.3.12`, on macOS `brew install python` or python.org. Raspberry Pi OS has it already.

### 1. Working folder and files

Create a dedicated empty folder and work there (e.g. `~/fm1-felucca`).

1. Find Felucca's latest stable release.
   Fetch `https://api.github.com/repos/hugelton/Felucca/releases/latest` and check `tag_name` and the `felucca-<version>.fwsc` file in `assets`.
   Don't use preview or experimental (prerelease) versions.
2. Download the `.fwsc` and the installer `https://raw.githubusercontent.com/hugelton/Felucca/main/tools/fm1_install.py`.
3. Compute the SHA-256 of the `.fwsc` and compare it with the published value — the asset's `digest` (`sha256:...`) in the API, or the release notes.
   If they don't match, stop and tell the user.
   For reference, 1.8.3 is `49af224db01eb1132b1f80b68788b62d949a8d2dae3b0ce10838c50bd43e34ec`.
4. Open `fm1_install.py` and read the description at the top and `main()`.
   Confirm it's a program that only talks USB MIDI SysEx.

### 2. Required libraries

```
pip install mido python-rtmidi
```

- If Raspberry Pi OS / Debian says `externally-managed-environment`, create a venv in the working folder and install there (`python3 -m venv .venv` → `.venv/bin/pip install mido python-rtmidi`). Or use `pip install --user --break-system-packages mido` and `sudo apt install python3-rtmidi`.
- Check: `python3 -P -c "import mido; print(mido.get_input_names())"`
- **Note**: don't use `python3 -I`. With `-I`, libraries in `~/.local` aren't loaded, and it fails because mido can't be found. On older Python without `-P`, leave `-P` out and run it in the working folder (where only the `.fwsc` and `fm1_install.py` are).

### 3. Connect the FM-1

Have the user turn on the FM-1 and connect it to the computer with a **USB cable that carries data** (charge-only cables won't work).
Have them close all software that uses MIDI, such as DAWs or synth editors.

Check:

- Linux: `lsusb` shows a Jieli device starting with `4c4a:` (or `1209:0001` if Felucca is already installed), and `aconnect -l` shows `USB Composite Device` (`Felucca` after Felucca is installed).
- Any OS: `mido.get_input_names()` from step 2 shows a name containing `USB Composite Device` or `Felucca`.

If it doesn't appear, have them try another cable, another USB port, then restart the FM-1, in that order.

### 4. Make sure USB is stable (Linux; required on a Home Assistant machine)

**On a machine running Home Assistant OS / Supervised**, HA's audio container `hassio_audio` keeps the FM-1's USB audio open. As a result, the FM-1 is known to disconnect from USB every few minutes to 25 minutes.

- Check: is `hassio_audio` in `docker ps`? If so, run:
  ```
  docker exec hassio_audio pactl list cards short
  docker exec hassio_audio pactl set-card-profile <card name containing Jieli or Felucca> off
  ```
  `scripts/fm1_audio_off.sh` in this repository does the same. MIDI keeps working. Replugging the FM-1 undoes it, so do it right before flashing.
  If the FM-1 will stay plugged in after flashing, suggest installing "Turn it off automatically every time" (the udev rule) from the README (needs sudo).
- Then watch for 10-20 minutes for disconnects (`scripts/fm1_watch_usb.sh 20`, or check `dmesg` for `USB disconnect`). Ask the user not to touch the FM-1 meanwhile.
- If it disconnects, don't flash. Look for the cause, or suggest flashing from another computer (Windows / Mac).
- **Don't let the user unplug the whole USB hub.** If a Zigbee dongle shares the hub, Home Assistant breaks.

On Windows / Mac too, if there are signs of disconnects (the device disappearing and reappearing), don't flash.

### 5. Read the device info (no writing)

```
python3 -P fm1_install.py --info
```

On Windows: `py -3 -P fm1_install.py --info`.

- Expected output: `FM-1_0xx  [running]  port: ...`. The stock firmware shows something like `FM-1_014`.
- If it says `[update loader (update not finished)]`, the previous flash stopped partway. Running step 6 completes it.
- If it isn't found (exit code 3), go back to step 3.
- The port is found automatically. Only ports that look like the FM-1 (fm-1 / felucca / composite, etc.) are checked; other devices aren't touched.
  If that doesn't work, specify it with `--port "USB Composite"` or `--port Felucca`.

### 6. Flash (after the user says "yes")

Do check 1 in "Places to stop and check", then run:

```
python3 -P fm1_install.py felucca-<version>.fwsc
```

- It asks `Install? ... [y/N]`. If your environment can't answer interactively, add `--yes` — only after the user has said "yes".
- It takes a few minutes. Progress shows as `writing NN%`.
- On success, it ends with `done: the FM-1 runs FM-1_9xx` and exit code 0.
- **If it's interrupted or errors out**, run the same command again (it's designed to finish the job).
- Exit codes: 1 cancelled / other, 2 bad arguments or file, 3 FM-1 not found, 4 connection lost, 5 timeout, 6 wrong model.

### 7. After flashing

- Run `--info` and check that the ID changed to `FM-1_9xx`.
- Have the user check that the FM-1's screen shows Felucca and the keys make sound.
- On a Home Assistant machine, reconnecting has undone the audio setting. If the FM-1 stays plugged in, run the off from step 4 again (decide on a permanent fix with the user).
- Point them to the Felucca wiki for how to use it (https://github.com/hugelton/Felucca/wiki ).

## Troubleshooting

| Symptom | What to do |
|---|---|
| Black screen, won't boot | If the computer shows `WL80UBOOT` (USB ID 4C4A:8057), the chip is in its built-in boot mode. Change the cable, close other MIDI software, and run step 6 again, or use the browser installer (https://hugelton.github.io/Felucca in Chrome / Edge). If that still fails, point them to [FM-1-Transporter](https://github.com/kurogedelic/FM-1-transporter) (needs a XIAO RP2040 and some wiring) |
| Want to go back to the stock firmware | The easiest is "Return to official V15" in the browser installer (it backs up work data first). From the terminal, get an unmodified `FM-1.fwsc` (V15 / V16) from M-VAVE and run `python3 -P fm1_install.py FM-1.fwsc` (the script checks the official file's SHA-256). M-VAVE's official updater works too, but Felucca projects are lost |
| `No module named 'mido'` | Check that you didn't add `-I`. Redo step 2 |
| Units with the newer flash chip (UC25HQ80) | Need Felucca 1.8.2 or later (the latest version is fine) |

## About the user's own patches (tell the user before flashing)

There's no known way to export the stock firmware's user patches over USB (it doesn't answer DX7-style dump requests either).
For patches they can't afford to lose, have them take photos or video of the values on screen before flashing.

## References

- Felucca: https://github.com/hugelton/Felucca (wiki: Installation / Troubleshooting)
- This repository's README: the build log and details of the USB disconnects with Home Assistant

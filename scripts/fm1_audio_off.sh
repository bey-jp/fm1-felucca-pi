#!/bin/sh
# Turn the FM-1's (official / Felucca) USB audio "off" in PulseAudio.
# When the Home Assistant OS / Supervised audio container (hassio_audio) keeps the FM-1's audio open,
# the FM-1 disconnects and reconnects from USB every few minutes to 25 minutes.
# MIDI keeps working. Replugging the FM-1 or restarting HA undoes this, so run it each time
# (or let the udev rule + fm1-audio-off.service in system/ do it).
#
# Usage:    sh fm1_audio_off.sh               ... targets HA's hassio_audio
#           PACTL=pactl sh fm1_audio_off.sh   ... plain Linux (PulseAudio / PipeWire-pulse)
# Restore:  pactl set-card-profile <card name> output:analog-stereo+input:analog-stereo
# Messages are in Japanese when the system language is Japanese (LANG=ja_JP...), otherwise English.
set -eu
PACTL=${PACTL:-"docker exec hassio_audio pactl"}
case "${LC_ALL:-${LC_MESSAGES:-${LANG:-}}}" in ja*) JA=1 ;; *) JA=0 ;; esac

cards=$($PACTL list cards short | awk '{print $2}' | grep -E 'Jieli_Technology_USB_Composite_Device|Felucca' || true)
if [ -z "$cards" ]; then
  if [ "$JA" = 1 ]; then echo "FM-1 のオーディオカードが見つかりません" >&2; else echo "FM-1 audio card not found" >&2; fi
  exit 1
fi
for c in $cards; do
  $PACTL set-card-profile "$c" off
  echo "off: $c"
done

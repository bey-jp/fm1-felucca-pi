#!/bin/sh
# Watch for FM-1 USB disconnects (to check it's stable before flashing).
# Usage: sh fm1_watch_usb.sh [minutes]   (default 20; needs permission to read dmesg)
# The FM-1's USB path (e.g. 1-2, or 1-2.3 behind a hub) is found automatically.
# Messages are in Japanese when the system language is Japanese (LANG=ja_JP...), otherwise English.
set -eu
case "${LC_ALL:-${LC_MESSAGES:-${LANG:-}}}" in ja*) JA=1 ;; *) JA=0 ;; esac
MIN=${1:-20}
path=""
for d in /sys/bus/usb/devices/*; do
  [ -f "$d/idVendor" ] || continue
  v=$(cat "$d/idVendor"); pr=$(cat "$d/product" 2>/dev/null || true)
  # official firmware = 4c4a:c755 (Jieli), Felucca = 1209:0001 (product "Felucca")
  if [ "$v" = "4c4a" ] || { [ "$v" = "1209" ] && [ "$pr" = "Felucca" ]; }; then path=$(basename "$d"); break; fi
done
if [ -z "$path" ]; then
  if [ "$JA" = 1 ]; then echo "FM-1 (USB ID 4c4a:xxxx / Felucca 1209:0001) が見つかりません" >&2; else echo "FM-1 (USB ID 4c4a:xxxx / Felucca 1209:0001) not found" >&2; fi
  exit 1
fi

start=$(cut -d' ' -f1 /proc/uptime | cut -d. -f1)
end=$((start + MIN * 60))
echo "watching usb $path for $MIN min from $(date +%T)"
while [ "$(cut -d' ' -f1 /proc/uptime | cut -d. -f1)" -lt "$end" ]; do
  if dmesg | awk -v s="$start" -F'[][]' '$2+0>s' | grep -q "usb $path: USB disconnect"; then
    echo "DISCONNECT at $(date +%T)"
    exit 2
  fi
  sleep 10
done
echo "STABLE for $MIN min (until $(date +%T))"

#!/usr/bin/env python3
"""Play a melody on the FM-1 / export it as .mid.
FM-1 でメロディを鳴らす / .mid に書き出す。

  python3 fm1_play.py rain              ... play "rain" on the FM-1
  python3 fm1_play.py morning --channel 2
  python3 fm1_play.py --list
  python3 fm1_play.py --export          ... write melodies/*.mid (for listening on a PC)

Melodies are in melodies/melodies.json. The output port is picked automatically (name contains Felucca / USB Composite).
Messages are in Japanese when the system language is Japanese (LANG=ja_JP...), otherwise English.
"""
import argparse, json, os, pathlib, re, sys, time
import mido

JA = (os.environ.get("LC_ALL") or os.environ.get("LC_MESSAGES") or os.environ.get("LANG") or "").startswith("ja")


def M(en, ja):
    return ja if JA else en


HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "melodies" / "melodies.json"
NAMES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
PORT_RE = re.compile(r"felucca|usb composite", re.I)


def note_num(name):
    m = re.fullmatch(r"([A-G])([#b]?)(-?\d)", name)
    if not m:
        raise ValueError(M(f"Can't read note name: {name}", f"音名が読めません: {name}"))
    n = NAMES[m[1]] + {"#": 1, "b": -1, "": 0}[m[2]]
    return 12 * (int(m[3]) + 1) + n          # C4 = 60


def events(mel, channel=None):
    """sequence of (seconds to wait, mido.Message)"""
    ch = (channel or mel.get("channel", 1)) - 1
    beat = 60.0 / mel.get("bpm", 120)
    gate = mel.get("gate", 0.8)
    for name, length, vel in mel["notes"]:
        dur = length * beat
        if name == "R":
            yield dur, None
            continue
        ns = [note_num(x) for x in name.split("+")]
        for n in ns:
            yield 0, mido.Message("note_on", channel=ch, note=n, velocity=vel)
        yield dur * gate, None
        for n in ns:
            yield 0, mido.Message("note_off", channel=ch, note=n, velocity=0)
        yield dur * (1 - gate), None


def find_port():
    for n in mido.get_output_names():
        if PORT_RE.search(n):
            return n
    sys.exit(M("FM-1 MIDI port not found", "FM-1 の MIDI ポートが見つかりません"))


def play(mel, channel=None, port=None):
    with mido.open_output(port or find_port()) as out:
        try:
            for wait, msg in events(mel, channel):
                if msg:
                    out.send(msg)
                if wait:
                    time.sleep(wait)
        finally:
            ch = (channel or mel.get("channel", 1)) - 1
            out.send(mido.Message("control_change", channel=ch, control=123, value=0))  # all notes off


def export(name, mel):
    mf = mido.MidiFile(ticks_per_beat=480)
    tr = mido.MidiTrack(); mf.tracks.append(tr)
    tempo = mido.bpm2tempo(mel.get("bpm", 120))
    tr.append(mido.MetaMessage("set_tempo", tempo=tempo))
    pending = 0.0
    for wait, msg in events(mel):
        if msg:
            tr.append(msg.copy(time=int(round(mido.second2tick(pending, 480, tempo)))))
            pending = 0.0
        pending += wait
    path = HERE / "melodies" / f"{name}.mid"
    mf.save(path)
    return path


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("melody", nargs="?")
    ap.add_argument("--channel", type=int, help=M("MIDI channel 1-16 (default: value in the JSON)", "MIDI チャンネル 1-16（既定は JSON の値）"))
    ap.add_argument("--port", help=M("output port name (default: automatic)", "出力ポート名（既定は自動）"))
    ap.add_argument("--gate", type=float, help=M("note length ratio 0-1 (default: value in the JSON; larger = LEDs stay lit longer)", "音の長さの割合 0-1（既定は JSON の値。大きいほど LED が長く光る）"))
    ap.add_argument("--bpm", type=float, help=M("tempo (default: value in the JSON)", "テンポ（既定は JSON の値）"))
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--export", action="store_true")
    a = ap.parse_args()
    data = {k: v for k, v in json.loads(DATA.read_text(encoding="utf-8")).items() if not k.startswith("_")}
    if a.list:
        for k, v in data.items():
            print(f"{k}\t{v.get('title_ja', v.get('title', '')) if JA else v.get('title', '')}")
        return
    if a.export:
        for k, v in data.items():
            print(export(k, v))
        return
    if a.melody not in data:
        ap.error(M("melody name: ", "メロディ名: ") + ", ".join(data))
    mel = dict(data[a.melody])
    if a.gate is not None:
        mel["gate"] = a.gate
    if a.bpm is not None:
        mel["bpm"] = a.bpm
    play(mel, a.channel, a.port)


if __name__ == "__main__":
    main()

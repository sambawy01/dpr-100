"""Original, sample-addressed fixtures. No detector generates labels."""

import hashlib
import json
import subprocess
from pathlib import Path

import mido
import numpy as np
from scipy.io import wavfile

PIN = "30b81185da39c87d1b498473236b59e3468a1276"
SR = 44100
PPQ = 480
VOICES = ("kick", "snare", "hat", "bass", "keys", "pluck")


def check(root):
    def git(*args):
        return subprocess.check_output(["git", "-C", root, *args]).decode().strip()

    if git("rev-parse", "HEAD") != PIN or git("status", "--porcelain", "--", "Web"):
        raise ValueError("Use a clean pinned TEMPU checkout")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def design(style, bpm, bars):
    parts = {v: [] for v in VOICES}
    chords = []
    for bar in range(bars):
        root = 48 + (0 if style == "static" else [0, 5, 8, 7][bar % 4])
        chord = [root, root + (4 if root == 56 else 3), root + 7]
        chords.append(chord)

        def add(v, b, n, d, amp, bar=bar):
            parts[v].append([4 * bar + b, n, d, amp])

        for i in range(4):
            if style != "broken" or i in (0, 2):
                add("kick", i, 36, 0.35, 1 if not i else 0.76)
            if i % 2:
                add("snare", i, 38, 0.24, 0.68)
            off = 2 / 3 if style == "swing" else 0.5
            add("hat", i + off, 42, 0.12, 0.52)
            add("bass", i + off, root - 12, 0.31, 0.82)
        if style == "broken":
            add("kick", 2.75, 36, 0.24, 0.62)
        for n in chord:
            add("keys", 0, n, 3.98, 0.47)
        if bar % 8 not in (0, 7):
            for j, b in enumerate((0.25, 1.75, 2.5, 3.25)):
                add("pluck", b, chord[(j + bar) % 3] + 12, 0.44, 0.65)
    edits = [{"track": "song", "title": style, "bpm": bpm, "bars": bars}]
    edits.extend(
        {
            "track": "new",
            "name": v,
            "voice": v,
            "period": bars * 4,
            "clips": [[0, bars * 4, 0]],
            "notes": notes,
        }
        for v, notes in parts.items()
    )
    return {"message": "Original validation score", "edits": edits}, chords


def verify_midi(path, plan):
    f = mido.MidiFile(path)
    meta, *parts = plan["edits"]
    if (f.type, f.ticks_per_beat, len(f.tracks)) != (1, PPQ, len(parts) + 1):
        raise ValueError("MIDI layout")
    if [
        (
            m.type,
            m.time,
            getattr(m, "tempo", None),
            getattr(m, "numerator", None),
            getattr(m, "denominator", None),
        )
        for m in f.tracks[0]
        if m.type != "end_of_track"
    ] != [
        ("set_tempo", 0, round(60e6 / meta["bpm"]), None, None),
        ("time_signature", 0, None, 4, 4),
    ]:
        raise ValueError("clock")
    for p, tr, ch in zip(parts, f.tracks[1:], (9, 9, 9, 0, 1, 2), strict=True):
        expected = []
        for b, n, d, a in p["notes"]:
            expected.extend(
                [
                    (round(PPQ * b), "note_on", ch, n, int(127 * a + 0.5)),
                    (round(PPQ * (b + d)), "note_off", ch, n, 0),
                ]
            )
        events = []
        tick = 0
        for m in tr:
            tick += m.time
            if m.type in ("note_on", "note_off"):
                events.append((tick, m.type, m.channel, m.note, m.velocity))
        if tr.name != p["name"] or sorted(events) != sorted(expected):
            raise ValueError("note mismatch " + tr.name)


def render(folder, root, style, bpm, bars):
    folder.mkdir(parents=True, exist_ok=True)
    plan, chords = design(style, bpm, bars)
    (folder / "plan.json").write_text(json.dumps(plan))
    subprocess.run(
        ["node", Path(__file__).with_name("bridge.cjs"), root, folder], check=True
    )
    verify_midi(folder / "notes.mid", plan)

    def sample(b):
        return round(round(PPQ * b) * SR * round(60e6 / bpm) / (PPQ * 1e6))

    length = sample(4 * bars)
    beats = [sample(i) for i in range(4 * bars)]
    truth = {
        "rate": SR,
        "beats": beats,
        "downbeats": beats[::4],
        "chord_midi_by_bar": chords,
        "samples": length,
        "notes": [],
        "tempu": PIN,
        "seed": 173,
    }
    mix = np.zeros((length, 2), "f")
    rng = np.random.default_rng(173)
    for part, pan in zip(
        plan["edits"][1:], (0, -0.15, 0.4, 0, -0.32, 0.27), strict=True
    ):
        voice = part["voice"]
        stem = np.zeros_like(mix)
        for b, n, d, a in part["notes"]:
            i, j = sample(b), sample(b + d)
            truth["notes"].append([voice, i, j, n, int(127 * a + 0.5)])
            t = np.arange(j - i) / SR
            if voice == "kick":
                y = (
                    0.32
                    * np.sin(2 * np.pi * (52 * t + 2 * (1 - np.exp(-65 * t))))
                    * np.exp(-20 * t)
                )
            elif voice in ("snare", "hat"):
                noise = rng.normal(size=len(t))
                y = (
                    0.104 * noise * np.exp(-30 * t)
                    if voice == "snare"
                    else 0.046 * np.diff(noise, prepend=0) * np.exp(-65 * t)
                )
            else:
                phase = 2 * np.pi * 440 * 2 ** ((n - 69) / 12) * t
                amp, decay = {
                    "bass": (0.18, 3),
                    "keys": (0.092, 0.24),
                    "pluck": (0.14, 12),
                }[voice]
                y = (
                    amp
                    * (np.sin(phase) + 0.21 * np.sin(2 * phase))
                    * np.exp(-decay * t)
                )
            y *= np.minimum(1, t * 750) * np.minimum(1, (t[-1] - t) * 100)
            stem[i:j] += a * y[:, None] * np.sqrt([1 - pan, 1 + pan])
        wavfile.write(folder / (voice + ".wav"), SR, stem)
        mix += stem
    if np.max(abs(mix)) >= 1:
        raise ValueError("clipped")
    wavfile.write(folder / "mix.wav", SR, mix)
    reconstructed = np.zeros_like(mix)
    for v in VOICES:
        rate, x = wavfile.read(folder / (v + ".wav"))
        if rate != SR or x.shape != mix.shape:
            raise ValueError("alignment")
        reconstructed += x
    np.testing.assert_array_equal(reconstructed, wavfile.read(folder / "mix.wav")[1])
    truth["sha256"] = {
        p.name: digest(p) for p in folder.iterdir() if p.name != "truth.json"
    }
    (folder / "truth.json").write_text(json.dumps(truth))
    return mix, truth

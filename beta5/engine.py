"""Isolated Forge round trip. Only locally generated projects are accepted."""

import hashlib
import io
import json
import zipfile
from xml.etree import ElementTree as ET

import numpy as np
import soundfile as sf
from scipy.io import wavfile

SR = 44100


def sha(data):
    return hashlib.sha256(data).hexdigest()


def wave(x):
    buf = io.BytesIO()
    wavfile.write(buf, SR, x)
    return buf.getvalue()


def require(ok, field):
    if not ok:
        raise ValueError(field)


def reopen(project, session, bpm, originals):
    with zipfile.ZipFile(io.BytesIO(project)) as z:
        doc = ET.fromstring(z.read("project.xml"))
        ET.fromstring(z.read("metadata.xml"))
        info = json.loads(z.read("voxa/dpr.json"))
        require(info["version"] == 1 and info["session"] == session, "session")
        require(doc.find("Application").get("name") == "Voxa Forge", "application")
        require(float(doc.find("Transport/Tempo").get("value")) == bpm, "tempo")
        meter = doc.find("Transport/TimeSignature")
        require(
            (int(meter.get("numerator")), meter.get("denominator"))
            == (session["meter"], "4"),
            "meter",
        )
        tracks = doc.findall("Structure/Track")
        lanes = doc.findall("Arrangement/Lanes/Lanes")
        require(
            len(tracks) == len(originals) == len(lanes) == len(info["media"]),
            "channels",
        )
        for tr, lane, m, (name, data) in zip(
            tracks, lanes, info["media"], originals.items(), strict=True
        ):
            require(
                tr.get("name") == name and lane.get("track") == tr.get("id"), "routing"
            )
            clip = lane.find("Clips/Clip")
            require(
                float(clip.get("time")) == 0
                and clip.find("Audio/File").get("path") == m["path"],
                "placement",
            )
            payload = z.read(m["path"])
            require(sha(payload) == m["sha256"] == sha(data), "media")
            x, sr = sf.read(io.BytesIO(payload), dtype="float32", always_2d=True)
            require(
                sr == SR and x.shape == (session["frames"], 2) and np.isfinite(x).all(),
                "format",
            )
            yield x


def schedule(events, meter):
    t = np.array(events["beats"], float)
    bars = np.array(events["downbeats"], float)
    dt = np.diff(t)
    require(np.isfinite(t).all() and (dt > 0).all(), "clock")
    bpm = round(60 / float(np.median(dt)), 2) if len(dt) else 120.0
    edits = []
    if not len(bars):
        return bpm, edits
    require(meter in (3, 4), "missing meter")
    period = 60 / bpm
    ix = np.searchsorted(t, bars)
    require(np.array_equal(t[ix], bars), "anchor mismatch")
    n = 8 * meter
    valid = [
        int(i)
        for i in ix
        if i + n < len(t)
        and np.all((dt[i : i + n] > 0.5 * period) & (dt[i : i + n] < 1.5 * period))
    ]
    for i in dict.fromkeys(valid[k] for k in (0, len(valid) // 2, -1) if valid):
        a, b = round(t[i] * SR), round(t[i + n] * SR)
        edits.append(
            {
                "start": a,
                "end": b,
                "grid_frames": round(n * period * SR),
                "confirmed_end": bool(i + n in ix),
            }
        )
    return bpm, edits


def render(x):
    import dawdreamer as daw

    engine = daw.RenderEngine(SR, 512)
    player = engine.make_playback_processor("source", np.ascontiguousarray(x.T))
    engine.load_graph([(player, [])])
    # Extra silent block avoids fractional-second API truncation.
    engine.render((len(x) + 512) / SR)
    y = engine.get_audio().T
    require(len(y) >= len(x) and not y[len(x) :].any(), "unexpected tail")
    return np.ascontiguousarray(y[: len(x)])


def bounce(x, edit, host=False):
    a, b = edit["start"], edit["end"]
    require(0 <= a < b <= len(x), "loop bounds")
    clip = x[a:b]
    repeated = np.tile(clip, (2, 1))
    payload = wave(render(repeated) if host else repeated)
    y, sr = sf.read(io.BytesIO(payload), dtype="float32")
    require(
        sr == SR
        and y.shape == (len(clip) * 2, 2)
        and np.array_equal(y[: len(clip)], clip)
        and np.array_equal(y[len(clip) :], clip),
        "bounce",
    )
    jump = float(np.max(np.abs(clip[-1] - clip[0])))
    return dict(
        **edit,
        sha256=sha(payload),
        step=jump,
        drift_ms=1000 * (len(clip) - edit["grid_frames"]) / SR,
    )


def run(writer, x, key, events, meter, save=None, host=False):
    bpm, edits = schedule(events, meter)
    session = {
        "input_sha256": key,
        "frames": len(x),
        "rate": SR,
        "meter": meter or 4,
        "meter_known": bool(meter),
        "tempo_known": len(events["beats"]) >= 2,
        "loops": edits,
    }
    originals = {"Full mix": wave(x)}
    project = writer("DPR Beta 5", bpm, originals, audit=session)
    (y,) = reopen(project, session, bpm, originals)
    if host:
        y = render(y)
    require(np.array_equal(x, y), "return")
    if save:
        save.write_bytes(project)
    loops = [bounce(y, e, host) for e in edits]
    return {
        "sha": key,
        "seconds": len(y) / SR,
        "bpm": bpm,
        "meter": meter,
        "pcm_sha": sha(y),
        "first_anchor": next(iter(events["downbeats"]), None),
        "loops": loops,
    }

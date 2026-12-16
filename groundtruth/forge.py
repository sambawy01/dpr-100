"""Offline integration probes. No API keys, server startup or user content."""

import ast
import hashlib
import io
import json
import math
import re
import struct
import subprocess
import sys
import wave
import zipfile
from pathlib import Path
from xml.etree import ElementTree

import numpy as np
from scipy.io import wavfile

from .source import SR, VOICES

VOXA = "557ced69e311e1ba13e497df64255f4a92023dae"


def load(repo):
    # Extract only these two reviewed definitions from the pinned Git object.
    source = subprocess.check_output(["git", "-C", repo, "show", VOXA + ":music.py"])
    if (
        hashlib.sha256(source).hexdigest()
        != "0b647c60f4b9c437feceff7a698ce45b8634d57d3310f3b53313048d6682259f"
    ):
        raise ValueError("Unexpected Voxa revision")
    names = ["build_dawproject_bytes", "compute_dpr100_quick"]
    parts = [
        n
        for n in ast.parse(source).body
        if isinstance(n, ast.FunctionDef) and n.name in names
    ]
    scope = {
        "io": io,
        "re": re,
        "math": math,
        "struct": struct,
        "wave": wave,
        "zipfile": zipfile,
    }
    exec(compile(ast.Module(body=parts, type_ignores=[]), "music.py", "exec"), scope)  # noqa: S102 - reviewed, hash-pinned functions
    return [scope[k] for k in names]


def pcm(x):
    buf = io.BytesIO()
    wavfile.write(buf, SR, np.rint(x * 32767).astype("<i2"))
    return buf.getvalue()


def probe(repo, folder):
    export, badge = load(repo)
    stems = {v: pcm(wavfile.read(folder / (v + ".wav"))[1]) for v in VOICES}
    bpm = json.loads((folder / "session.json").read_text())["bpm"]
    project = export("Validation", bpm, stems)
    (folder.parent / "example.dawproject").write_bytes(project)
    with zipfile.ZipFile(io.BytesIO(project)) as z:
        xml = ElementTree.fromstring(z.read("project.xml"))
        refs = xml.findall(".//File")
        if float(xml.find(".//Tempo").attrib["value"]) != bpm or len(refs) != len(
            VOICES
        ):
            raise ValueError("transport or track count")
        if [z.read(e.attrib["path"]) for e in refs] != list(stems.values()):
            raise ValueError("audio mismatch")
    try:
        with zipfile.ZipFile(
            io.BytesIO(export("Test", None, {"Kick & Bass": stems["kick"]}))
        ) as z:
            ElementTree.fromstring(z.read("project.xml"))
        escaped = True
    except ElementTree.ParseError:
        escaped = False
    mix = wavfile.read(folder / "mix.wav")[1]
    audio = pcm(mix)
    # Fourteen seconds at 44.1 kHz guarantees the quick path skips frames.
    x = np.full((14 * SR, 2), 0.01, "f")
    x[1000] = 1
    return {
        "voxa": VOXA,
        "stems": len(refs),
        "ampersand_xml_parses": escaped,
        "stereo": badge(audio),
        "flag_only": badge(audio, native_multitrack=True),
        "known_peak_dbfs": 0,
        "reported_peak": badge(pcm(x))["true_peak_dbtp"],
        "float32_supported": badge((folder / "mix.wav").read_bytes()) is not None,
    }


if __name__ == "__main__":
    print(json.dumps(probe(*map(Path, sys.argv[1:])), indent=2))

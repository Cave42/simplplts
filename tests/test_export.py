import re
import subprocess
import sys

import altair as alt
import pytest

import simplplts as spl

vlc = pytest.importorskip("vl_convert")

_FONTS = re.compile(rb"/BaseFont\s*/[A-Z]{6}\+([A-Za-z0-9-]+)")


def _chart():
    spl.register()
    return (
        alt.Chart(alt.Data(values=[{"x": 1, "y": 2}]))
        .mark_point()
        .encode(x="x:Q", y="y:Q")
        .properties(title="Hello", width=100, height=100)
    )


def test_save_writes_every_format_in_latin_modern(tmp_path):
    paths = spl.save(_chart(), "fig", tmp_path / "out")
    assert [p.name for p in paths] == ["fig.png", "fig.pdf", "fig.svg"]
    assert all(p.stat().st_size > 0 for p in paths)
    fonts = set(_FONTS.findall(paths[1].read_bytes()))
    assert any(f.startswith(b"LMRoman") for f in fonts), fonts


def test_unregistered_vl_convert_falls_back(tmp_path):
    """Why register_vl_convert exists: a fresh process without it embeds no LM.

    Run in a subprocess, since registration is process-wide and cannot be undone.
    """
    code = (
        "import altair as alt, simplplts as spl, vl_convert as vlc, sys\n"
        "spl.register()\n"
        "c = alt.Chart(alt.Data(values=[{'x': 1}])).mark_point().encode(x='x:Q')"
        ".properties(title='Hello')\n"
        "sys.stdout.buffer.write(vlc.vegalite_to_pdf(c.to_dict()))\n"
    )
    pdf = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, check=True
    ).stdout
    assert not any(f.startswith(b"LMRoman") for f in _FONTS.findall(pdf))


def test_register_vl_convert_is_idempotent(tmp_path):
    first = spl.fonts.register_vl_convert(tmp_path)
    assert spl.fonts.register_vl_convert(tmp_path) == first
    assert len(list(first.glob("*.otf"))) == len(spl.fonts.otf_bytes()) == 3

import json
from pathlib import Path

import altair as alt
import pytest

import simplplts as spl

GOLDEN = Path(__file__).parent / "data" / "notebook_theme_2026-12.json"


def test_matches_notebook_theme():
    """The defaults reproduce the theme the notebooks inlined before the port.

    The golden file was dumped from tree_score_spike_mut_counts.py's own theme
    cell. A deliberate style change should update it, not this test.
    """
    assert spl.minimal_config() == json.loads(GOLDEN.read_text())


def test_sizes_scale_from_base():
    cfg = spl.minimal_config(base=10, scale=2)
    assert cfg["axis"]["titleFontSize"] == 10
    assert cfg["axis"]["labelFontSize"] == 5
    assert cfg["title"]["fontSize"] == 20


def test_category_override_and_disable():
    assert spl.minimal_config(category=["#000000"])["range"]["category"] == ["#000000"]
    assert "category" not in spl.minimal_config(category=False)["range"]


def test_sf_shuffle_only_touches_distinct_head():
    shuffled = spl.sf_categorical()
    assert sorted(shuffled[:11]) == sorted(spl.SF[:11])
    assert shuffled[11:] == list(spl.SF[11:])
    assert spl.sf_categorical(shuffle_seed=None) == list(spl.SF)


def test_register_and_render():
    """The theme registers, is enabled, and a chart using it compiles in Vega."""
    vlc = pytest.importorskip("vl_convert")
    spl.register()
    assert alt.theme.active == spl.THEME_NAME
    chart = alt.Chart(alt.Data(values=[{"x": 1, "y": 2, "c": "a"}])).mark_point().encode(
        x="x:Q", y="y:Q", color="c:N"
    )
    spec = chart.to_dict()
    assert spec["config"]["axis"]["domainColor"] == spl.INK
    assert vlc.vegalite_to_svg(spec).startswith("<svg")


def test_font_css_bundled():
    assert spl.fonts.css_path().is_file()
    assert "Latin Modern Roman" in spl.fonts.css_text()

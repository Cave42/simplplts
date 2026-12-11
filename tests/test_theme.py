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


def test_macaw_endpoints_and_stops():
    assert spl.macaw(9) == list(spl.MACAW)
    assert spl.macaw(2) == [spl.MACAW[0], spl.MACAW[-1]]
    assert spl.macaw(1) == [spl.MACAW[0]]
    assert spl.macaw(2, start=0.5, stop=0.5) == [spl.MACAW[4]] * 2


def test_macaw_matches_numpy_interp():
    """The pure-Python sampler equals the np.interp version notebooks inlined."""
    np = pytest.importorskip("numpy")
    ramp = np.array([[int(c[i : i + 2], 16) for i in (1, 3, 5)] for c in spl.MACAW])
    stops = np.linspace(0, 1, len(ramp))
    for n, stop in ((12, 1.0), (7, 0.8)):
        expected = [
            "#" + "".join(f"{round(np.interp(t, stops, ramp[:, k])):02x}" for k in range(3))
            for t in np.linspace(0, stop, n)
        ]
        assert spl.macaw(n, stop=stop) == expected


def test_macaw_rejects_bad_arguments():
    with pytest.raises(ValueError):
        spl.macaw(0)
    with pytest.raises(ValueError):
        spl.macaw(3, start=0.8, stop=0.2)


def test_legend_symbols_follow_point_scale():
    legend = spl.minimal_config(point_scale=4)["legend"]
    assert legend["symbolSize"] == 400


def test_title_is_centered():
    """Chart titles sit over the plot, not at its left edge.

    Vega-Lite defaults a title's anchor to "start"; the theme centers it so a
    figure's title reads as the figure's, not as a left-hung label.
    """
    assert spl.minimal_config()["title"]["anchor"] == "middle"

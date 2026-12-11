import altair as alt
import pytest

import simplplts as spl


def _chart():
    return (
        alt.Chart(alt.Data(values=[{"x": 1, "y": 2}]))
        .mark_point()
        .encode(x="x:Q", y="y:Q")
        .properties(width=300, height=200)
    )


def test_fit_width_fills_the_container_axes_included():
    spec = spl.fit_width(_chart()).to_dict()
    assert spec["width"] == "container"
    assert spec["autosize"] == {"type": "fit-x", "contains": "padding"}
    assert spec["height"] == 200


def test_fit_width_sets_height_and_leaves_the_original_alone():
    chart = _chart()
    assert spl.fit_width(chart, height=120).to_dict()["height"] == 120
    assert chart.to_dict()["width"] == 300


def test_fit_width_takes_layers_and_configured_charts():
    layered = alt.layer(_chart(), _chart()).configure_title(fontSize=20)
    assert spl.fit_width(layered).to_dict()["width"] == "container"


@pytest.mark.parametrize(
    "chart",
    [
        alt.hconcat(_chart(), _chart()),
        alt.vconcat(_chart(), _chart()),
        _chart().encode(column="x:N"),
        _chart().facet(row="x:N"),
    ],
)
def test_fit_width_refuses_concats_and_facets(chart):
    with pytest.raises(TypeError, match="cannot fill a container"):
        spl.fit_width(chart)


def test_save_refuses_a_container_width_chart(tmp_path):
    with pytest.raises(ValueError, match="fixed-width"):
        spl.save(spl.fit_width(_chart()), "fig", tmp_path)

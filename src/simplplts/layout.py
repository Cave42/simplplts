"""Fit a chart to the width of whatever holds it: a marimo cell, a page column.

    spl.save(chart, "fig1", "results/")   # the fixed-size copy, for files
    spl.fit_width(chart)                  # the same chart, filling the cell

`width="container"` alone sizes the PLOT AREA to the container, so the axis
labels and title hang outside it and the cell scrolls sideways. `fit_width`
also sets `autosize` to `fit-x` with `contains="padding"`, which fits the
whole chart, axes included, into the container's width.
"""

import altair as alt

# Vega-Lite fills a container only with a single view or a layer: a concat or
# a facet ignores `width="container"` and keeps its own size.
_UNFITTABLE = (alt.HConcatChart, alt.VConcatChart, alt.ConcatChart, alt.FacetChart)
_FACET_CHANNELS = ("facet", "row", "column")

CONTAINER = "container"


def _is_faceted(chart):
    encoding = getattr(chart, "encoding", alt.Undefined)
    if encoding is alt.Undefined:
        return False
    return any(
        getattr(encoding, channel, alt.Undefined) is not alt.Undefined
        for channel in _FACET_CHANNELS
    )


def fit_width(chart, height=None):
    """A copy of `chart` that fills its container's width, axes included.

    `height` (pixels) replaces the chart's own if given; a container sets no
    height, so a short cell is a matter of passing one. The chart passed in is
    left unchanged, so keep it for `spl.save`, which needs a fixed width.

    Raises on a concatenated or faceted chart, which Vega-Lite cannot fit to
    a container: fit each panel instead, or stack them with marimo's
    `mo.vstack`.
    """
    if isinstance(chart, _UNFITTABLE) or _is_faceted(chart):
        raise TypeError(
            f"a {type(chart).__name__} with concatenated or faceted panels cannot "
            "fill a container (Vega-Lite ignores width='container' there); fit "
            "each panel and stack them instead"
        )
    properties = {
        "width": CONTAINER,
        "autosize": alt.AutoSizeParams(type="fit-x", contains="padding"),
    }
    if height is not None:
        properties["height"] = height
    return chart.properties(**properties)


def is_container_width(chart):
    """Whether `chart` takes its width from its container."""
    return getattr(chart, "width", alt.Undefined) == CONTAINER

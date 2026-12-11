"""prettypyplot's `minimal` style as an Altair theme.

pplt itself only sets matplotlib rcParams, so the values are PORTED rather than
applied. The theme also forces a LIGHT chart whatever marimo's display theme:
rendering dark, marimo's frontend hands vega-embed the `dark` theme, but a
chart's own `config` overrides the embed theme, so every key the dark theme
would set is pinned here.
"""

import altair as alt

from simplplts.colors import INK, MACAW, sf_categorical

# pplt's mode scaling, one step past `print` (12 pt) for on-screen reading: a
# 15 pt base, with matplotlib's "small" (ticks, legends) and "large" (titles) a
# factor of SCALE either side of it.
BASE = 15
SCALE = 1.2

# Every dot at 1.5x Vega's default diameter; area goes as its square.
POINT_SCALE = 1.5**2

# What pplt's default `latex=True` renders in. The browser has no LaTeX, so the
# font has to be embedded: see `simplplts.fonts`.
FONT = "Latin Modern Roman, Computer Modern, serif"

THEME_NAME = "pplt_minimal"


def minimal_config(
    base=BASE,
    scale=SCALE,
    point_scale=POINT_SCALE,
    ink=INK,
    font=FONT,
    category=None,
    ramp=MACAW,
):
    """The Vega-Lite `config` dict of the minimal theme.

    `category` defaults to `sf_categorical()`; pass a list to override, or
    False to leave Vega's own categorical scheme in place.
    """
    small, large = base / scale, base * scale
    if category is None:
        category = sf_categorical()
    ranges = {"ramp": list(ramp), "heatmap": list(ramp)}
    if category is not False:
        ranges = {"category": list(category), **ranges}

    return {
        "background": "white",
        "font": font,
        # Minimal drops the top/right spines: no view frame, each axis draws
        # its own domain line on the left/bottom.
        "view": {"stroke": None},
        "title": {
            "color": ink,
            "subtitleColor": ink,
            "subtitleFontStyle": "italic",
            "fontSize": large,
            "subtitleFontSize": base,
            "fontWeight": "normal",
            # Centered over the plot. Vega-Lite anchors a title at "start",
            # which hangs it off the left edge and reads as a label on the
            # y-axis rather than as the figure's title.
            "anchor": "middle",
            # Space between the title block and the chart, with or without a
            # subtitle. Vega's default 4px crowds the plot or a facet's panel
            # headers.
            "offset": 8,
        },
        "style": {
            "guide-label": {"fill": ink},
            "guide-title": {"fill": ink},
            "group-title": {"fill": ink},
        },
        "axis": {
            "grid": False,
            "domain": True,
            "domainColor": ink,
            "domainWidth": 0.8,
            "tickColor": ink,
            "tickWidth": 0.8,
            "tickSize": 3.5,
            "labelPadding": 3.5,
            "labelColor": ink,
            "labelFontSize": small,
            "titleColor": ink,
            "titleFontSize": base,
            "titleFontWeight": "normal",
        },
        # Legends read as a caption row under the title rather than pplt's
        # framed box beside the plot: unframed, and off the right edge, where
        # they would cost width the plot can use.
        "legend": {
            "labelColor": ink,
            "titleColor": ink,
            "labelFontSize": small,
            # No legend titles: under the chart title the entries name
            # themselves. Zeroed here rather than `title=None` per chart
            # because a chart that sets a title explicitly beats a config
            # `title`; a zero size and padding measure the same height as no
            # title at all.
            "titleFontSize": 0,
            "titlePadding": 0,
            "orient": "top",
            "direction": "horizontal",
            # A top legend never wraps on its own: 11 series in one row
            # measured 1385px against a 700px chart. Three per row fits long
            # series names once the label limit is lifted past Vega's 160px
            # default, which truncates them.
            "columns": 3,
            "labelLimit": 260,
            "padding": 5,
            # Legend symbols at the marks' own scale: Vega's default 100 px²
            # symbol reads small beside points drawn POINT_SCALE larger, and
            # its 1 px stroke thinner than the lines it names.
            "symbolSize": 100 * point_scale,
            "symbolStrokeWidth": 1.5,
            # Centered under the title instead of hugging the left edge. Vega's
            # legend layout, passed through by Vega-Lite; it has to live in a
            # theme because Altair's per-chart `configure_legend` schema
            # rejects the object form.
            "layout": {"top": {"anchor": "middle"}},
        },
        "header": {
            "labelColor": ink,
            "titleColor": ink,
            "labelFontSize": base,
            "titleFontSize": base,
        },
        "text": {"fontSize": small},
        "line": {"strokeWidth": 1.5},
        "point": {"size": 36 * point_scale},
        "circle": {"size": 36 * point_scale},
        "range": ranges,
    }


def register(name=THEME_NAME, enable=True, **config_kwargs):
    """Register the minimal theme with Altair under `name`, enabled by default.

    Keyword arguments go to `minimal_config`. Registered globally, so it also
    reaches charts built inside other modules.
    """

    @alt.theme.register(name, enable=enable)
    def _theme():
        return alt.theme.ThemeConfig({"config": minimal_config(**config_kwargs)})

    return name

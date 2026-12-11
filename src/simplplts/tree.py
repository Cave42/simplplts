"""A rectangular phylogeny in Altair, styled after a Nextstrain (Auspice) tree.

    import simplplts as spl
    chart = spl.tree_chart(nodes, x="date", clade="clade")

`nodes` is one row per node -- `node_id`, `parent_id` (empty or NaN at the
root), the x column (dates or divergence) and, optionally, a clade column.
The tree is ladderized and laid out here; no tree package is needed.

What is drawn, as Auspice draws it:

- every branch in its node's clade color, the vertical connector at an
  internal node in that node's own;
- tips only, no internal-node dots, each a lightened fill inside a ring of
  the clade's full color, so overlapping tips stay distinct;
- optional labels on chosen nodes, set just above the middle of the branch
  leading into each, over a white halo;
- optionally, a set of branches drawn over the rest in one strong color (a
  trunk, say), which no clade color is.

Clade colors follow Nextstrain's own assignment (`nextstrain_clade_colors`):
a chronological purple -> red ramp, so a clade's color also reads as its age.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from importlib import resources

import altair as alt
import pandas as pd

from simplplts.colors import INK

_PALETTE_DIR = ("assets", "nextstrain")

# Auspice's look, as the defaults of `tree_chart`.
TIP_SIZE = 22
TIP_STROKE_WIDTH = 0.8
TIP_FILL_LIGHTEN = 0.15
BRANCH_WIDTH = 1.1
HIGHLIGHT_COLOR = "black"
HIGHLIGHT_WIDTH = 1.8
LABEL_FONT_SIZE = 8
# The initial view's margin, as a fraction of each axis's span, so the
# outermost tips and labels sit inside the frame rather than on its edge.
PAD = 0.04
# The color of a node whose clade is missing or has no color.
NO_CLADE_COLOR = "#b3b3b3"


# --------------------------------------------------------------------------
# Colors
# --------------------------------------------------------------------------


def _palette_text(name: str) -> str:
    return (resources.files("simplplts").joinpath(*_PALETTE_DIR, name)).read_text()


def nextstrain_clade_order() -> list[str]:
    """Nextstrain's SARS-CoV-2 clades in its chronological order (display labels).

    Display labels, as Nextstrain and UShER annotations write them: "20I
    (Alpha)", not "20I". Vendored from nextstrain/ncov; see
    `assets/nextstrain/SOURCE.md`.
    """
    return _palette_text("clade_order.txt").splitlines()


def nextstrain_clade_colors(clades: Iterable[str]) -> dict[str, str]:
    """`clade -> hex` for `clades`, as Nextstrain's `assign-clade-colors.py` does it.

    The clades present, in Nextstrain's chronological order, take row N of its
    palette file when N are present. A clade the ordering does not know still
    gets a slot, after the ranked ones and in sorted order, rather than going
    uncolored. Empty and missing labels are ignored.
    """
    present = {str(c) for c in clades if isinstance(c, str) and c != ""}
    if not present:
        return {}
    schemes = [
        line.split("\t") for line in _palette_text("color_schemes.tsv").splitlines()
    ]
    if len(present) > len(schemes):
        raise ValueError(
            f"{len(present)} clades, but Nextstrain's palette file holds schemes "
            f"for at most {len(schemes)}"
        )
    ranked = [c for c in nextstrain_clade_order() if c in present]
    ranked += sorted(present - set(ranked))
    return dict(zip(ranked, schemes[len(ranked) - 1]))


def lighten(color: str, by: float) -> str:
    """`color` (#rrggbb) mixed toward white by the fraction `by` (0 keeps it)."""
    if not 0.0 <= by <= 1.0:
        raise ValueError(f"need 0 <= by <= 1, got {by}")
    rgb = [int(color[i : i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(c + (255 - c) * by):02x}" for c in rgb)


# --------------------------------------------------------------------------
# Layout
# --------------------------------------------------------------------------


def _is_root_parent(parent) -> bool:
    return (
        parent is None
        or (isinstance(parent, float) and pd.isna(parent))
        or parent == ""
    )


def tree_layout(
    nodes: pd.DataFrame, node: str = "node_id", parent: str = "parent_id"
) -> pd.DataFrame:
    """A ladderized rectangular layout: `nodes` with `y`, `y_lo`, `y_hi`, `n_tips`.

    Children are visited largest first (by descendant-tip count, ties by id),
    so the big lineages run in one direction. Tips take consecutive integer
    `y` in that depth-first order, and an internal node sits at the midpoint
    of its first and last child's `y`. `y_lo`/`y_hi` are an internal node's
    span over its children, the vertical connector drawn at its x (NaN at a
    tip). `x` is the caller's: the layout only orders rows.

    Raises unless there is exactly one root, and on a parent that is not a node.
    """
    ids = nodes[node].astype(str).tolist()
    known = set(ids)
    if len(known) != len(ids):
        raise ValueError(f"{node!r} holds duplicate ids")
    children: dict[str, list[str]] = {n: [] for n in ids}
    roots = []
    for n, p in zip(ids, nodes[parent]):
        if _is_root_parent(p):
            roots.append(n)
        elif str(p) not in known:
            raise ValueError(f"node {n!r} has parent {p!r}, which is not a node")
        else:
            children[str(p)].append(n)
    if len(roots) != 1:
        raise ValueError(f"expected exactly one root, found {len(roots)}: {roots[:5]}")

    # Tip counts by an iterative post-order: a ladderized SARS-CoV-2 tree is
    # caterpillar-like, and its depth is bounded by nothing here.
    n_tips: dict[str, int] = {}
    stack: list[tuple[str, bool]] = [(roots[0], False)]
    while stack:
        n, expanded = stack.pop()
        if expanded or not children[n]:
            n_tips[n] = sum(n_tips[c] for c in children[n]) or 1
        else:
            stack.append((n, True))
            stack.extend((c, False) for c in children[n])

    y: dict[str, float] = {}
    span: dict[str, tuple[float, float]] = {}
    next_tip = 0
    stack = [(roots[0], False)]
    while stack:
        n, expanded = stack.pop()
        kids = sorted(children[n], key=lambda c: (-n_tips[c], c))
        if not kids:
            y[n] = float(next_tip)
            next_tip += 1
        elif expanded:
            span[n] = (y[kids[0]], y[kids[-1]])
            y[n] = (y[kids[0]] + y[kids[-1]]) / 2.0
        else:
            stack.append((n, True))
            stack.extend((c, False) for c in reversed(kids))

    key = nodes[node].astype(str)
    return nodes.assign(
        y=key.map(y),
        y_lo=key.map(lambda n: span[n][0] if n in span else float("nan")),
        y_hi=key.map(lambda n: span[n][1] if n in span else float("nan")),
        n_tips=key.map(n_tips),
    )


# --------------------------------------------------------------------------
# The chart
# --------------------------------------------------------------------------


def _x_encodings(xs: pd.Series, title: str, pad: float):
    """(scale, encoding for `x`, encoding for `x0`) for dates or numbers.

    Dates get one tick per January 1 inside the data's own range -- not the
    padded domain's, whose right-hand margin would otherwise carry a year
    label no node reaches.
    """
    lo, hi = xs.min(), xs.max()
    margin = pad * (hi - lo)
    if pd.api.types.is_datetime64_any_dtype(xs):
        scale = alt.Scale(
            domain=[(lo - margin).isoformat(), (hi + margin).isoformat()], nice=False
        )
        years = [
            alt.DateTime(year=year)
            for year in range(lo.year, hi.year + 1)
            if pd.Timestamp(year=year, month=1, day=1) >= lo
        ]
        axis = alt.Axis(format="%Y", values=years)
        kind = "T"
    else:
        scale = alt.Scale(domain=[float(lo - margin), float(hi + margin)], nice=False)
        axis = alt.Axis()
        kind = "Q"
    return (
        scale,
        alt.X(f"x:{kind}", title=title, scale=scale, axis=axis),
        alt.X(f"x0:{kind}", title=title, scale=scale, axis=axis),
        kind,
    )


def tree_chart(
    nodes: pd.DataFrame,
    x: str,
    clade: str | None = "clade",
    *,
    node: str = "node_id",
    parent: str = "parent_id",
    colors: Mapping[str, str] | None = None,
    highlight: Iterable[str] = (),
    labels: Mapping[str, str] | None = None,
    x_title: str | None = None,
    width: float | str = 900,
    height: float = 640,
    title: str | None = None,
    tip_size: float = TIP_SIZE,
    tip_lighten: float = TIP_FILL_LIGHTEN,
    branch_width: float = BRANCH_WIDTH,
    highlight_color: str = HIGHLIGHT_COLOR,
    highlight_width: float = HIGHLIGHT_WIDTH,
    label_font_size: float = LABEL_FONT_SIZE,
    pad: float = PAD,
    interactive: bool = True,
) -> alt.LayerChart:
    """The tree in `nodes` as a layered Altair chart, Nextstrain-styled.

    - `x`: the column giving each node's position -- datetimes (a dated tree)
      or numbers (divergence, say). Dates are read with `pd.to_datetime`, and
      a timezone is dropped.
    - `clade`: the column giving each node's clade, internal nodes included,
      since branches are colored by it. None draws the tree uncolored.
    - `colors`: `clade -> hex`. Defaults to `nextstrain_clade_colors` over
      the clades present; pass your own for non-SARS-CoV-2 clades.
    - `highlight`: ids of nodes whose BRANCH (the one leading into the node)
      is drawn over the rest in `highlight_color`. Each connector is drawn
      only over the highlighted children's span, so the path does not run up
      a side lineage's vertical.
    - `labels`: `node id -> text`, drawn above the middle of the branch into
      that node (at the node itself for the root), with a ringed dot on the
      node in its clade's color.

    `width="container"` fills a marimo cell or other container; a saved
    static copy needs a number. Hover a tip for its id, clade and x.
    """
    laid = tree_layout(nodes, node=node, parent=parent)
    ids = laid[node].astype(str)
    xs = laid[x]
    if not pd.api.types.is_numeric_dtype(xs):
        xs = pd.to_datetime(xs)
        if getattr(xs.dt, "tz", None) is not None:
            xs = xs.dt.tz_localize(None)
    clades = (
        laid[clade].fillna("").astype(str)
        if clade is not None
        else pd.Series("", index=laid.index)
    )
    frame = pd.DataFrame(
        {
            "node": ids.to_numpy(),
            "parent": laid[parent].map(lambda p: "" if _is_root_parent(p) else str(p)),
            "x": xs.to_numpy(),
            "y": laid["y"].to_numpy(),
            "y_lo": laid["y_lo"].to_numpy(),
            "y_hi": laid["y_hi"].to_numpy(),
            "clade": clades.to_numpy(),
            # A node with no children has no connector span.
            "is_tip": laid["y_lo"].isna().to_numpy(),
        }
    )
    x_of = dict(zip(frame["node"], frame["x"]))
    frame["x0"] = frame["parent"].map(lambda p: x_of.get(p) if p else None)

    if colors is None:
        colors = nextstrain_clade_colors(frame["clade"])
    frame["color"] = frame["clade"].map(lambda c: colors.get(c, NO_CLADE_COLOR))

    scale, x_enc, x0_enc, kind = _x_encodings(frame["x"], x_title or x, pad)
    y_max = float(frame["y"].max())
    y_scale = alt.Scale(
        domain=[-pad * y_max, y_max * (1 + pad)], reverse=True, nice=False
    )
    y_enc = alt.Y("y:Q", scale=y_scale, axis=None)
    y_span = alt.Y("y_lo:Q", scale=y_scale, axis=None)
    color = alt.Color("color:N", scale=None)
    x_tooltip = (
        alt.Tooltip("x:T", title=x_title or x, format="%Y-%m-%d")
        if kind == "T"
        else alt.Tooltip("x:Q", title=x_title or x, format=".4g")
    )

    branches = frame[frame["parent"] != ""]
    elbows = frame[frame["y_lo"].notna()]
    layers = [
        alt.Chart(branches[["x", "x0", "y", "color"]])
        .mark_rule(strokeWidth=branch_width)
        .encode(x=x0_enc, x2="x", y=y_enc, color=color),
        alt.Chart(elbows[["x", "y_lo", "y_hi", "color"]])
        .mark_rule(strokeWidth=branch_width)
        .encode(x=x_enc, y=y_span, y2="y_hi", color=color),
    ]

    tips = frame[frame["is_tip"]].assign(
        fill=lambda f: f["color"].map(lambda c: lighten(c, tip_lighten))
    )
    layers.append(
        alt.Chart(tips[["node", "x", "y", "clade", "color", "fill"]])
        .mark_point(filled=True, size=tip_size, strokeWidth=TIP_STROKE_WIDTH, opacity=1)
        .encode(
            x=x_enc,
            y=y_enc,
            fill=alt.Fill("fill:N", scale=None),
            stroke=alt.Stroke("color:N", scale=None),
            tooltip=[alt.Tooltip("node:N"), alt.Tooltip("clade:N"), x_tooltip],
        )
    )

    highlight = {str(h) for h in highlight}
    if highlight:
        lit = branches[branches["node"].isin(highlight)]
        y_of = dict(zip(frame["node"], frame["y"]))
        lit_elbows = (
            lit.groupby("parent")["y"]
            .agg(["min", "max"])
            .reset_index()
            .assign(
                y_node=lambda f: f["parent"].map(y_of),
                y_lo=lambda f: f[["min", "y_node"]].min(axis=1),
                y_hi=lambda f: f[["max", "y_node"]].max(axis=1),
                x=lambda f: f["parent"].map(x_of),
            )
        )
        layers += [
            alt.Chart(lit[["node", "x", "x0", "y"]])
            .mark_rule(strokeWidth=highlight_width, color=highlight_color)
            .encode(
                x=x0_enc,
                x2="x",
                y=y_enc,
                tooltip=[alt.Tooltip("node:N", title="child"), x_tooltip],
            ),
            alt.Chart(lit_elbows[["x", "y_lo", "y_hi"]])
            .mark_rule(strokeWidth=highlight_width, color=highlight_color)
            .encode(x=x_enc, y=y_span, y2="y_hi"),
        ]

    if labels:
        marked = frame[frame["node"].isin({str(k) for k in labels})].assign(
            text=lambda f: f["node"].map({str(k): v for k, v in labels.items()}),
            # Above the MIDDLE of the branch into the node, as Auspice places
            # a branch label; the root has no branch, so its label sits on it.
            x_label=lambda f: [
                x1 if pd.isna(x0) else x0 + (x1 - x0) / 2
                for x0, x1 in zip(f["x0"], f["x"])
            ],
        )
        x_label = alt.X(f"x_label:{kind}", scale=scale)
        text = {
            "align": "center",
            "baseline": "bottom",
            "dy": -2,
            "fontSize": label_font_size,
        }
        layers += [
            alt.Chart(marked[["node", "x", "y", "clade", "color", "text"]])
            .mark_point(
                size=40, filled=True, stroke=highlight_color, strokeWidth=0.8, opacity=1
            )
            .encode(
                x=x_enc,
                y=y_enc,
                fill=alt.Fill("color:N", scale=None),
                tooltip=[
                    alt.Tooltip("text:N", title="label"),
                    alt.Tooltip("node:N"),
                    alt.Tooltip("clade:N"),
                    x_tooltip,
                ],
            ),
            # A white halo under each label, legible on a branch or a tip cloud.
            alt.Chart(marked[["x_label", "y", "text"]])
            .mark_text(**text, stroke="white", strokeWidth=2.5, strokeJoin="round")
            .encode(x=x_label, y=y_enc, text="text:N", color=alt.value("white")),
            alt.Chart(marked[["x_label", "y", "text"]])
            .mark_text(**text)
            .encode(x=x_label, y=y_enc, text="text:N", color=alt.value(INK)),
        ]

    properties = {"width": width, "height": height}
    if title is not None:
        properties["title"] = title
    chart = alt.layer(*layers).properties(**properties)
    return chart.interactive() if interactive else chart

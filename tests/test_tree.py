import math

import pandas as pd
import pytest

import simplplts as spl

# root ─┬─ a ─┬─ t1
#       │     ├─ t2
#       │     └─ t3
#       └─ t4
NODES = pd.DataFrame(
    {
        "node_id": ["root", "a", "t1", "t2", "t3", "t4"],
        "parent_id": [None, "root", "a", "a", "a", "root"],
        "date": pd.to_datetime(
            [
                "2020-01-01",
                "2020-06-01",
                "2021-03-01",
                "2021-05-01",
                "2022-02-01",
                "2020-09-01",
            ]
        ),
        "clade": [
            "19A",
            "20I (Alpha)",
            "20I (Alpha)",
            "20I (Alpha)",
            "21K (BA.1)",
            "19A",
        ],
    }
)


def _y(laid):
    return dict(zip(laid["node_id"], laid["y"]))


def test_layout_ladderizes_larger_child_first():
    laid = spl.tree_layout(NODES)
    y = _y(laid)
    # `a` (3 tips) comes before `t4` (1 tip); its tips take 0..2 in id order.
    assert [y[t] for t in ("t1", "t2", "t3", "t4")] == [0.0, 1.0, 2.0, 3.0]
    assert y["a"] == 1.0  # midpoint of first and last child, 0 and 2
    assert y["root"] == 2.0  # midpoint of a (1.0) and t4 (3.0)
    row = laid.set_index("node_id")
    assert (row.loc["a", "y_lo"], row.loc["a", "y_hi"]) == (0.0, 2.0)
    assert math.isnan(row.loc["t1", "y_lo"])
    assert row.loc["root", "n_tips"] == 4


def test_layout_accepts_empty_string_root_parent():
    laid = spl.tree_layout(NODES.assign(parent_id=NODES["parent_id"].fillna("")))
    assert _y(laid) == _y(spl.tree_layout(NODES))


@pytest.mark.parametrize(
    "parents, match",
    [
        ([None, None, "a", "a", "a", "root"], "exactly one root"),
        ([None, "root", "a", "a", "a", "nope"], "not a node"),
    ],
)
def test_layout_rejects_malformed_trees(parents, match):
    with pytest.raises(ValueError, match=match):
        spl.tree_layout(NODES.assign(parent_id=parents))


def test_layout_handles_a_deep_caterpillar():
    # Deeper than Python's recursion limit: the layout must be iterative.
    n = 5000
    ids = [f"n{i}" for i in range(n)]
    nodes = pd.DataFrame({"node_id": ids, "parent_id": [None] + ids[:-1]})
    assert spl.tree_layout(nodes)["y"].notna().all()


def test_nextstrain_colors_take_row_n_in_chronological_order():
    colors = spl.nextstrain_clade_colors(["21K (BA.1)", "19A", "20I (Alpha)", "", None])
    assert list(colors) == ["19A", "20I (Alpha)", "21K (BA.1)"]
    # Row 3 of the palette file is the 3-color scheme.
    assert all(c.startswith("#") and len(c) == 7 for c in colors.values())
    assert len(set(colors.values())) == 3


def test_nextstrain_colors_place_unknown_clades_last():
    colors = spl.nextstrain_clade_colors(["zzz", "19A", "aaa"])
    assert list(colors) == ["19A", "aaa", "zzz"]


def test_clade_order_is_chronological_display_labels():
    order = spl.nextstrain_clade_order()
    assert order[0] == "19A"
    assert order.index("20I (Alpha)") < order.index("21K (BA.1)")


def test_lighten():
    assert spl.lighten("#000000", 0) == "#000000"
    assert spl.lighten("#000000", 1) == "#ffffff"
    assert spl.lighten("#204060", 0.5) == "#90a0b0"
    with pytest.raises(ValueError):
        spl.lighten("#000000", 1.5)


def _layer_data(chart):
    spec = chart.to_dict()
    datasets = spec["datasets"]
    return [datasets[layer["data"]["name"]] for layer in spec["layer"]]


def test_tree_chart_draws_branches_tips_highlight_and_labels():
    spl.register()
    chart = spl.tree_chart(
        NODES,
        x="date",
        highlight=["a", "t3"],
        labels={"a": "Alpha", "root": "19A"},
        title="t",
    )
    branches, elbows, tips, lit, lit_elbows, dots, _halo, text = _layer_data(chart)
    assert len(branches) == 5  # every node but the root
    assert len(elbows) == 2  # root and a
    assert sorted(t["node"] for t in tips) == ["t1", "t2", "t3", "t4"]
    assert sorted(b["node"] for b in lit) == ["a", "t3"]
    # The highlighted connector at `a` spans only t3 and a itself, not t1/t2.
    a_elbow = next(e for e in lit_elbows if e["y_lo"] == 1.0)
    assert (a_elbow["y_lo"], a_elbow["y_hi"]) == (1.0, 2.0)
    assert sorted(t["text"] for t in text) == ["19A", "Alpha"]
    assert sorted(d["node"] for d in dots) == ["a", "root"]
    # Branches carry their clade's Nextstrain color; tips a lighter fill.
    colors = spl.nextstrain_clade_colors(NODES["clade"])
    assert {b["color"] for b in branches} <= set(colors.values())
    t1 = next(t for t in tips if t["node"] == "t1")
    assert t1["fill"] == spl.lighten(t1["color"], spl.tree.TIP_FILL_LIGHTEN)


def test_tree_chart_year_ticks_stay_inside_the_data():
    spec = spl.tree_chart(NODES, x="date").to_dict()
    values = spec["layer"][0]["encoding"]["x"]["axis"]["values"]
    # 2020-01-01 is the earliest date itself; no tick in the right-hand pad.
    assert [v["year"] for v in values] == [2020, 2021, 2022]


def test_tree_chart_takes_a_numeric_x_and_no_clades():
    nodes = NODES.assign(div=[0.0, 1.0, 3.0, 4.0, 6.0, 2.0])
    spec = spl.tree_chart(nodes, x="div", clade=None, interactive=False).to_dict()
    assert spec["layer"][0]["encoding"]["x"]["type"] == "quantitative"


def test_tree_chart_renders(tmp_path):
    pytest.importorskip("vl_convert")
    paths = spl.save(
        spl.tree_chart(NODES, x="date", labels={"a": "Alpha"}), "tree", tmp_path
    )
    assert all(p.stat().st_size > 0 for p in paths)


def test_import_needs_no_pandas():
    """The theme stays pandas-free: only a tree call loads `simplplts.tree`."""
    import subprocess
    import sys

    code = (
        "import sys; sys.modules['pandas'] = None\n"
        "import simplplts as spl\n"
        "spl.register()\n"
        "assert 'simplplts.tree' not in sys.modules\n"
    )
    subprocess.run([sys.executable, "-c", code], check=True)

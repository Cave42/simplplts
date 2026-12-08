"""The vendored pplt values still match an installed prettypyplot.

Skipped unless prettypyplot is importable: `uv run --group pplt pytest`.
"""

import pytest

import simplplts as spl

pplt = pytest.importorskip("prettypyplot")
mpl = pytest.importorskip("matplotlib")


def test_ink_and_gray():
    assert spl.INK == pplt.colors.default_grays.dark
    assert spl.LIGHT_GRAY == pplt.colors.default_grays.light


def test_macaw_ramp():
    pplt.colors.load_cmaps()
    cmap = mpl.colormaps["macaw"]
    assert list(spl.MACAW) == [mpl.colors.to_hex(cmap(i / 8)) for i in range(9)]

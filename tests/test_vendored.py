"""The vendored pplt values still match an installed prettypyplot.

Skipped unless prettypyplot is importable: `uv run --group pplt pytest`.
"""

import pytest

import altair_pplt as ap

pplt = pytest.importorskip("prettypyplot")
mpl = pytest.importorskip("matplotlib")


def test_ink_and_gray():
    assert ap.INK == pplt.colors.default_grays.dark
    assert ap.LIGHT_GRAY == pplt.colors.default_grays.light


def test_macaw_ramp():
    pplt.colors.load_cmaps()
    cmap = mpl.colormaps["macaw"]
    assert list(ap.MACAW) == [mpl.colors.to_hex(cmap(i / 8)) for i in range(9)]

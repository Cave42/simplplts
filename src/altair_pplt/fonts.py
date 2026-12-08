"""The embedded Latin Modern Roman font the theme's `font` names.

Bundled as CSS @font-face rules with the OTF inlined as base64 (CTAN
fonts/lm, GUST Font License), so charts do not depend on the viewer having the
font installed.

marimo reads `App(css_file=...)` as a path relative to the notebook, so it
cannot point into an installed package. Either copy the file next to the
notebook once (`write_css`), or inject it from a cell with `marimo_style()`.
"""

import shutil
from importlib import resources
from pathlib import Path

_CSS = "latin_modern.css"


def css_path():
    """Filesystem path of the bundled font CSS."""
    return Path(str(resources.files("altair_pplt") / "assets" / _CSS))


def css_text():
    """The bundled font CSS as a string."""
    return (resources.files("altair_pplt") / "assets" / _CSS).read_text()


def write_css(dest):
    """Copy the font CSS to `dest` (a file or a directory) and return the path."""
    dest = Path(dest)
    if dest.is_dir():
        dest = dest / _CSS
    shutil.copyfile(css_path(), dest)
    return dest


def marimo_style():
    """The font CSS as a marimo `Html` <style> element, for display in a cell."""
    import marimo as mo

    return mo.Html(f"<style>{css_text()}</style>")

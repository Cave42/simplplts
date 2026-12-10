"""The embedded Latin Modern Roman font the theme's `font` names.

Bundled as CSS @font-face rules with the OTF inlined as base64 (CTAN
fonts/lm, GUST Font License), so charts do not depend on the viewer having the
font installed.

marimo reads `App(css_file=...)` as a path relative to the notebook, so it
cannot point into an installed package. Either copy the file next to the
notebook once (`write_css`), or inject it from a cell with `marimo_style()`.

vl-convert, which Altair's `chart.save()` renders PNG/PDF/SVG through, reads
only font files, never CSS, so a saved chart falls back to serif unless
`register_vl_convert()` has run. `simplplts.save` calls it for you.
"""

import base64
import os
import re
import shutil
from importlib import resources
from pathlib import Path

_CSS = "latin_modern.css"
_OTF = re.compile(r"data:font/otf;base64,([A-Za-z0-9+/=]+)")
_registered = set()


def css_path():
    """Filesystem path of the bundled font CSS."""
    return Path(str(resources.files("simplplts") / "assets" / _CSS))


def css_text():
    """The bundled font CSS as a string."""
    return (resources.files("simplplts") / "assets" / _CSS).read_text()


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


def otf_bytes():
    """The OTF files inlined in the font CSS, in the order the CSS lists them."""
    return [base64.b64decode(b64) for b64 in _OTF.findall(css_text())]


def _default_font_dir():
    cache = os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache"
    return Path(cache) / "simplplts" / "fonts"


def register_vl_convert(font_dir=None):
    """Write the bundled OTFs to `font_dir` and register it with vl-convert.

    `font_dir` defaults to `$XDG_CACHE_HOME/simplplts/fonts`. Safe to call
    repeatedly: a directory is registered once per process. Returns the
    directory.
    """
    import vl_convert

    font_dir = Path(font_dir) if font_dir is not None else _default_font_dir()
    font_dir = font_dir.expanduser().resolve()
    if font_dir in _registered:
        return font_dir
    font_dir.mkdir(parents=True, exist_ok=True)
    for i, data in enumerate(otf_bytes()):
        path = font_dir / f"latin_modern_{i}.otf"
        if not path.exists() or path.read_bytes() != data:
            path.write_bytes(data)
    vl_convert.register_font_directory(str(font_dir))
    _registered.add(font_dir)
    return font_dir

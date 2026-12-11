"""Save a chart's static copies in the theme's font."""

from pathlib import Path

from simplplts import fonts
from simplplts.layout import is_container_width

# Twice the pixel density, so a PNG stays sharp on a high-DPI screen or a slide.
PNG_SCALE = 2


def save(chart, stem, out_dir=".", formats=("png", "pdf", "svg")):
    """Write `out_dir/stem.<fmt>` for each of `formats`; return the paths.

    Registers the bundled Latin Modern with vl-convert first, without which the
    saved copies fall back to serif. Save a chart with a fixed width:
    vl-convert has no container for `width="container"` to fill.
    """
    if is_container_width(chart):
        # vl-convert would quietly fall back to Vega's default width.
        raise ValueError(
            f"{stem!r} takes its width from a container, which a saved copy has "
            "none of: save the fixed-width chart, not the `spl.fit_width` copy"
        )
    fonts.register_vl_convert()
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for fmt in formats:
        path = out_dir / f"{stem}.{fmt}"
        chart.save(str(path), **({"scale_factor": PNG_SCALE} if fmt == "png" else {}))
        paths.append(path)
    return paths

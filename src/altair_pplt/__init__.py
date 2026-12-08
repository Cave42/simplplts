"""prettypyplot's `minimal` figure style, ported to an Altair theme.

    import altair_pplt as ap
    ap.register()      # registers and enables the "pplt_minimal" theme
"""

from altair_pplt import colors, fonts
from altair_pplt.colors import (
    BEFORE_AFTER,
    INK,
    LIGHT_GRAY,
    MACAW,
    SF,
    SF_NAMED,
    sf_categorical,
)
from altair_pplt.theme import (
    BASE,
    FONT,
    POINT_SCALE,
    SCALE,
    THEME_NAME,
    minimal_config,
    register,
)

__all__ = [
    "BASE",
    "BEFORE_AFTER",
    "FONT",
    "INK",
    "LIGHT_GRAY",
    "MACAW",
    "POINT_SCALE",
    "SCALE",
    "SF",
    "SF_NAMED",
    "THEME_NAME",
    "colors",
    "fonts",
    "minimal_config",
    "register",
    "sf_categorical",
]

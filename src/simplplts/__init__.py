"""prettypyplot's `minimal` figure style, ported to an Altair theme.

    import simplplts as spl
    spl.register()      # registers and enables the "pplt_minimal" theme
"""

from simplplts import colors, fonts
from simplplts.colors import (
    BEFORE_AFTER,
    INK,
    LIGHT_GRAY,
    MACAW,
    SF,
    SF_NAMED,
    sf_categorical,
)
from simplplts.theme import (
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

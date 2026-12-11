"""prettypyplot's `minimal` figure style, ported to an Altair theme.

import simplplts as spl
spl.register()      # registers and enables the "pplt_minimal" theme
spl.tree_chart(nodes, x="date")   # a Nextstrain-styled rectangular tree
"""

from simplplts import colors, fonts
from simplplts.colors import (
    BEFORE_AFTER,
    INK,
    LIGHT_GRAY,
    MACAW,
    SF,
    SF_NAMED,
    macaw,
    sf_categorical,
)
from simplplts.export import save
from simplplts.layout import fit_width
from simplplts.theme import (
    BASE,
    FONT,
    POINT_SCALE,
    SCALE,
    THEME_NAME,
    minimal_config,
    register,
)

# The tree needs pandas, which the theme does not (altair no longer pulls it
# in), so `simplplts.tree` loads on first use: `import simplplts` stays
# pandas-free, and only a tree call needs the `tree` extra.
_TREE_NAMES = (
    "lighten",
    "nextstrain_clade_colors",
    "nextstrain_clade_order",
    "tree_chart",
    "tree_layout",
)


def __getattr__(name):
    if name == "tree" or name in _TREE_NAMES:
        import importlib

        tree = importlib.import_module("simplplts.tree")
        return tree if name == "tree" else getattr(tree, name)
    raise AttributeError(f"module 'simplplts' has no attribute {name!r}")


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
    "fit_width",
    "fonts",
    "lighten",
    "macaw",
    "minimal_config",
    "nextstrain_clade_colors",
    "nextstrain_clade_order",
    "register",
    "save",
    "sf_categorical",
    "tree",
    "tree_chart",
    "tree_layout",
]

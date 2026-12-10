"""Colours: prettypyplot's ink and ramp, and the San Francisco categorical palette.

The pplt values are VENDORED rather than read from prettypyplot at import, so
this package needs neither pplt nor matplotlib. `tests/test_vendored.py`
re-derives them from an installed pplt and fails if they drift.
"""

import random

# pplt.colors.default_grays (prettypyplot 0.13.3). `dark` is the ink every
# text, tick and spine is drawn in; `light` is pplt's light gray.
INK = "#4d4f53"
LIGHT_GRAY = "#dddfe5"

# pplt's `macaw` colormap sampled at 9 even stops, i / 8 for i in 0..8: what the
# notebooks computed as `mpl.colormaps["macaw"](i / 8)`. Used for Vega's `ramp`
# and `heatmap` ranges, which interpolate between stops.
MACAW = (
    "#310d80",
    "#0239aa",
    "#215e87",
    "#267b83",
    "#529379",
    "#89a66e",
    "#cbb269",
    "#fac847",
    "#fef412",
)



def macaw(n, start=0.0, stop=1.0):
    """`n` evenly spaced colours along the macaw ramp, as hex strings.

    For a discrete ordered scale (one colour per rung of a ladder, say), where
    Vega's `ramp` range does not apply. Interpolated linearly in RGB between
    the 9 vendored stops. `start`/`stop` crop the ramp: its far end, #fef412,
    nearly vanishes on white, so a scale whose last colour must stay visible
    passes a `stop` below 1.
    """
    if n < 1:
        raise ValueError(f"n must be at least 1, got {n}")
    if not 0.0 <= start <= stop <= 1.0:
        raise ValueError(f"need 0 <= start <= stop <= 1, got {start}, {stop}")
    rgb = [tuple(int(c[i : i + 2], 16) for i in (1, 3, 5)) for c in MACAW]
    segments = len(rgb) - 1
    out = []
    for k in range(n):
        t = start if n == 1 else start + (stop - start) * k / (n - 1)
        i = min(int(t * segments), segments - 1)
        frac = t * segments - i
        out.append(
            "#"
            + "".join(
                f"{round(a + (b - a) * frac):02x}" for a, b in zip(rgb[i], rgb[i + 1])
            )
        )
    return out


# San Francisco palette, in GREEDY CIELAB ORDER: each colour is the one farthest
# from every colour before it, not the order the palette was listed in. The list
# holds near-duplicates (five reds within ~9 dE of each other, two navies 3 dE
# apart) and six near-whites, and a categorical scale takes colours from the
# front: in this order the first 11 are all >= 19 dE apart. The near-duplicates
# follow, and the pale colours (L* > 75, nearly invisible on white at 0.4
# opacity) come last, so a figure with up to 11 series reaches neither.
SF_NAMED = (
    ("#1C3F94", "Golden State Warriors"),
    ("#EC9B26", "Balmy Alley"),
    ("#2A6130", "Golden Gate Park"),
    ("#C0392B", "Cable Car"),
    ("#A5826A", "Twin Peaks"),
    ("#0F5A6C", "Lands End"),
    ("#9B59A0", "Haight Street"),
    ("#7A8425", "Dolores Park"),
    ("#E08072", "Lombard Street"),
    ("#B4783F", "Pier 39 Sea Lions"),
    ("#D9A97E", "Palace of Fine Arts"),
    ("#DD5A2E", "SF Giants"),
    ("#EDA24E", "Mission Burrito"),
    ("#D8391F", "Fisherman's Wharf"),
    ("#2C4A1E", "Presidio"),
    ("#C7401F", "Sutro Tower"),
    ("#C0472A", "Golden Gate Bridge"),
    ("#E2932E", "Sourdough Bread"),
    ("#1E3F8F", "16th Avenue Tiled Steps"),
    ("#DCCBA0", "Ocean Beach"),
    ("#D6D0C4", "Coit Tower"),
    ("#E5D2CA", "Alcatraz"),
    ("#B8DCE8", "Painted Ladies"),
    ("#E4E3E6", "Karl the Fog"),
    ("#E9E6F0", "Ferry Building"),
)
SF = tuple(hex_ for hex_, _ in SF_NAMED)

# How many leading SF colours are mutually distinct (>= 19 dE); see above.
SF_N_DISTINCT = 11


def sf_categorical(shuffle_seed=7, n_distinct=SF_N_DISTINCT):
    """The SF palette as a categorical range, with its distinct head shuffled.

    Only the first `n_distinct` colours are shuffled: which series gets which
    colour is a matter of taste, but shuffling all 25 would pull the
    near-duplicates and pale colours forward. Seeded so colours are stable
    across runs; change the seed to reshuffle, or pass None to keep greedy order.
    """
    colors = list(SF)
    if shuffle_seed is not None:
        head = colors[:n_distinct]
        random.Random(shuffle_seed).shuffle(head)
        colors[:n_distinct] = head
    return colors


# A two-level contrast, e.g. before/after a cutoff: Golden State Warriors blue
# reads as the baseline, Cable Car red as the departure from it.
BEFORE_AFTER = ("#1C3F94", "#C0392B")

# simplplts

An Altair theme with my figure defaults, inspired by [prettypyplot](https://github.com/braniii/prettypyplot)'s `minimal` style, so interactive Vega-Lite charts look like the matplotlib figures pplt produces.

```python
import simplplts as spl

spl.register()                 # registers and enables the "pplt_minimal" theme
spl.register(base=12)          # pplt's `print` size instead of the 15 pt default
spl.register(category=False)   # keep Vega's categorical scheme
```

Each `register` call re-registers the theme, so it's safe to call from a marimo cell.

```python
spl.save(chart, "fig1", "results/")    # fig1.png (2x), fig1.pdf, fig1.svg in Latin Modern
spl.macaw(6)                           # 6 hex colours along the macaw ramp, for an ordered scale
spl.macaw(6, stop=0.8)                 # the same, with the near-white yellow end cropped off
```

```python
spl.fit_width(chart)                   # fill a marimo cell's width, axes and title included
spl.fit_width(chart, height=400)       # ... at a chosen height
```

`spl.fit_width` returns a copy and leaves `chart` alone, so show the copy and save the original: a saved file has no container to fill, and `spl.save` refuses a container-width chart rather than quietly saving it at Vega's default width. It also sets `autosize` to `fit-x` with `contains="padding"`: `width="container"` alone sizes only the plot area to the cell, so the axes hang over its edge and the cell scrolls sideways. Concatenated and faceted charts can't fill a container in Vega-Lite, so it raises on those; fit each panel and stack them with `mo.vstack`. For more room still, open the notebook with `marimo.App(width="full")`.

Use `spl.save` instead of `chart.save` for static copies. Altair renders them through vl-convert, which reads font files but never CSS. Without the fonts registered, a saved chart quietly falls back to DejaVu Serif. `spl.save` registers them first. To call `chart.save` yourself, run `spl.fonts.register_vl_convert()` once beforehand.

## What's included

- `minimal_config(...)`: the Vega-Lite `config` dict:
  - Latin Modern Roman type.
  - Spines on the left and bottom only, with no grid.
  - pplt's dark-gray ink on every guide.
  - Sizes scaled from one base size.
  - A centred top legend with no title, its symbols scaled with the points.
  - A forced light background, so marimo's dark mode can't recolour the chart.
- `colors`:
  - pplt's `INK`, `LIGHT_GRAY` and its `macaw` ramp (`MACAW`), with the hex values vendored.
  - The San Francisco palette `SF`, stored in greedy CIELAB order, with `sf_categorical()`.
  - `BEFORE_AFTER`, a two-colour pair.
  - `macaw(n, start, stop)`: `n` evenly spaced colours along the ramp, for a discrete ordered scale where Vega's `ramp` range doesn't apply.
- `fonts`: the embedded Latin Modern font CSS. marimo resolves `App(css_file=...)` relative to the notebook, so either:
  - copy the CSS next to the notebook once with `spl.fonts.write_css("notebooks/")`, or
  - display `spl.fonts.marimo_style()` from a cell.

  `register_vl_convert()` writes the OTFs to `$XDG_CACHE_HOME/simplplts/fonts` and registers them for saved copies.
- `save(chart, stem, out_dir, formats)`: PNG, PDF and SVG copies, with the fonts registered.
- `fit_width(chart, height)`: a copy of `chart` that fills its container's width, axes included.
- `tree`: `tree_chart`, `tree_layout`, `nextstrain_clade_colors`; see [Trees](#trees).

## Trees

`spl.tree_chart` draws a rectangular phylogeny styled after a Nextstrain (Auspice) tree, with no tree package. It needs pandas, from the `tree` extra (`simplplts[tree]`); `import simplplts` itself does not.

```python
chart = spl.tree_chart(
    nodes,                        # one row per node: node_id, parent_id (empty/NaN at the root), ...
    x="date",                     # datetimes (a dated tree) or numbers (divergence)
    clade="clade",                # every node's clade, internal ones included
    highlight=trunk_ids,          # branches (by child id) drawn over the rest in black
    labels={"node_7": "Alpha"},   # text above the middle of the branch into each node
    x_title="Date",
)
spl.save(chart, "tree", "results/")
chart.properties(width="container")   # fill a marimo cell
```

- The tree is ladderized: the larger child first, tips on consecutive rows, each internal node at the midpoint of its outer children (`spl.tree_layout`).
- Every branch takes its node's clade colour. Only tips are drawn, each a lightened fill (`tip_lighten`) inside a ring of the full colour.
- The initial view has a 4% margin (`pad`). On a date axis, ticks fall on each January 1 inside the data, so the margin carries no extra year. The chart zooms and pans unless `interactive=False`.
- Clade colours default to `spl.nextstrain_clade_colors(clades)`, Nextstrain's own assignment: the clades present, in its chronological order, take row N of its palette when N are present (purple → red). Labels are Nextstrain's display form, "20I (Alpha)". Pass `colors=` for other clades.

The palette files are vendored from [nextstrain/ncov](https://github.com/nextstrain/ncov) (MIT); see `src/simplplts/assets/nextstrain/SOURCE.md`.

## Install (from a uv project)

The repo is private, so git needs GitHub credentials on the machine (e.g. `gh auth login && gh auth setup-git`).

```toml
[project]
dependencies = ["simplplts"]

[tool.uv.sources]
simplplts = { git = "https://github.com/Cave42/simplplts", branch = "master" }
```

`uv.lock` pins the commit. After pushing a style change, update a project with `uv lock --upgrade-package simplplts && uv sync`. To change the style and see it live in a project, swap the source to `{ path = "<path to your clone>", editable = true }` for the moment, and don't commit that swap.

## Tests

```
uv run pytest                 # theme, palette, render, saved-figure fonts
uv run --group pplt pytest    # also checks the vendored colours against prettypyplot, and macaw() against np.interp
```

## License

BSD 3-Clause; see [LICENSE](LICENSE).

simplplts is inspired by [prettypyplot](https://github.com/braniii/prettypyplot) by Daniel Nagel (BSD 3-Clause). The `INK`, `LIGHT_GRAY` and `MACAW` colour values in `colors.py` are taken from prettypyplot, so its copyright notice is kept in `LICENSE`. simplplts is not affiliated with or endorsed by prettypyplot.

The Nextstrain clade palette (`assets/nextstrain/`) is from [nextstrain/ncov](https://github.com/nextstrain/ncov), under the MIT License; see [LICENSES/NEXTSTRAIN-NCOV-LICENSE.txt](LICENSES/NEXTSTRAIN-NCOV-LICENSE.txt).

The embedded Latin Modern Roman fonts (`assets/latin_modern.css`) are from [CTAN fonts/lm](https://ctan.org/pkg/lm), distributed under the GUST Font License; see [LICENSES/GUST-FONT-LICENSE.txt](LICENSES/GUST-FONT-LICENSE.txt).

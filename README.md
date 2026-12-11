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

The embedded Latin Modern Roman fonts (`assets/latin_modern.css`) are from [CTAN fonts/lm](https://ctan.org/pkg/lm), distributed under the GUST Font License; see [LICENSES/GUST-FONT-LICENSE.txt](LICENSES/GUST-FONT-LICENSE.txt).

# altair-pplt

[prettypyplot](https://github.com/braniii/prettypyplot)'s `minimal` figure style, ported to an Altair theme, so interactive Vega-Lite charts look like the matplotlib figures pplt produces.

```python
import altair_pplt as ap

ap.register()                 # registers and enables the "pplt_minimal" theme
ap.register(base=12)          # pplt's `print` size instead of the 15 pt default
ap.register(category=False)   # keep Vega's categorical scheme
```

Each `register` call re-registers the theme, so it's safe to call from a marimo cell.

## What's included

- `minimal_config(...)`: the Vega-Lite `config` dict:
  - Latin Modern Roman type.
  - Spines on the left and bottom only, with no grid.
  - pplt's dark-gray ink on every guide.
  - Sizes scaled from one base size.
  - A centred top legend with no title.
  - A forced light background, so marimo's dark mode can't recolour the chart.
- `colors`:
  - pplt's `INK`, `LIGHT_GRAY` and its `macaw` ramp (`MACAW`), with the hex values vendored.
  - The San Francisco palette `SF`, stored in greedy CIELAB order, with `sf_categorical()`.
  - `BEFORE_AFTER`, a two-colour pair.
- `fonts`: the embedded Latin Modern font CSS. marimo resolves `App(css_file=...)` relative to the notebook, so either:
  - copy the CSS next to the notebook once with `ap.fonts.write_css("notebooks/")`, or
  - display `ap.fonts.marimo_style()` from a cell.

## Install (from a uv project)

The repo is private, so git needs GitHub credentials on the machine (e.g. `gh auth login && gh auth setup-git`).

```toml
[project]
dependencies = ["altair-pplt"]

[tool.uv.sources]
altair-pplt = { git = "https://github.com/Cave42/altair-pplt", branch = "master" }
```

`uv.lock` pins the commit. After pushing a style change, update a project with `uv lock --upgrade-package altair-pplt && uv sync`. To change the style and see it live in a project, swap the source to `{ path = "<path to your clone>", editable = true }` for the moment, and don't commit that swap.

## Tests

```
uv run pytest                 # theme, palette, render
uv run --group pplt pytest    # also checks the vendored colours against prettypyplot
```

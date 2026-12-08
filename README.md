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

## Install (editable, from a uv project)

```toml
[project]
dependencies = ["altair-pplt"]

[tool.uv.sources]
altair-pplt = { path = "../altair-pplt", editable = true }
```

## Tests

```
uv run pytest                 # theme, palette, render
uv run --group pplt pytest    # also checks the vendored colours against prettypyplot
```

# Nextstrain clade colors

Vendored from `nextstrain/ncov` at commit
`5949c4044edb3c25ab9bce03286bac8d5b1ce337`, fetched 2026-09-23 (MIT; see
`LICENSES/NEXTSTRAIN-NCOV-LICENSE.txt`).

- `color_schemes.tsv`: first 100 rows of
  https://github.com/nextstrain/ncov/blob/master/defaults/color_schemes.tsv.
  Row N is the N-color palette used when N clades are present.
- `clade_order.txt`: the `clade_membership` rows of
  https://github.com/nextstrain/ncov/blob/master/defaults/color_ordering.tsv,
  in upstream order, with `19A`..`20G` put back in front (`20E` bare, matching
  the MAT labels, not `20E (EU1)`). The current upstream file drops these older
  clades because nextstrain.org only colors recent ones.

Assignment follows `scripts/assign-clade-colors.py` / `color_utils.assign_scheme`:
keep the ordered clades that are present, then pair them with row N.

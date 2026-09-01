# Output reference

| File | Purpose |
|---|---|
| `pattern.png` | Exact-size RGBA cell pattern; authoritative raster geometry. |
| `preview.png` | Enlarged nearest-neighbor pattern preview. |
| `preview-on-grid.png` | Pattern over checkerboard; distinguishes white beads from empty cells. |
| `distance-preview.png` | Small normal-viewing-distance recognition check. |
| `bead-layout-preview.png` | Deterministic size-labelled circular-bead engineering render made from the exact grid. |
| `effect-preview.png` | Required synthetic handheld finished-craft photo, generated separately from each validated board size. |
| `face-detail.png` | Enlarged face inspection image. |
| `fitted-subject.png` | Designed subject fitted to the target grid before palette mapping. |
| `semantic-design.png` | Visualized body, head, face, and focus regions. |
| `semantic-weight.png` | Cell-level information-priority heat map. |
| `grid.png` | Numbered construction chart with MARD legend. |
| `grid.csv` | Row/column MARD code matrix; empty cell means no bead. |
| `color-counts.csv` | Required count, reserve, and purchase quantity per code. |
| `pattern.json` | Grid, palette references, boxes, design mode, portrait view, and feature anchors. |
| `summary.json` | Validation results, portrait view, and project statistics. |
| `size-comparison.png` | Multi-size-only side-by-side comparison made from validated 52×52 and 78×78 effect previews. |

## Source of truth

For construction, use `grid.png`, `grid.csv`, `color-counts.csv`, and `pattern.png`. A generated craft photograph is presentation imagery and must never be used to infer cell counts.

## Required checks

- `summary.json.ok` is `true`.
- Grid dimensions equal the requested board.
- Used colors do not exceed the requested limit.
- Sum of color counts equals the occupied-cell count.
- All codes exist in the selected palette.
- White subject cells remain opaque.
- A declared profile has exactly one validated visible-eye highlight motif and no synthetic second-eye requirement.
- A declared back view has no facial anchors and retains a validated head/hair anchor plus sufficient body/pose mass.
- Human visual review approves `distance-preview.png` and `preview-on-grid.png`.
- `bead-layout-preview.png` agrees exactly with the deterministic grid. `effect-preview.png` exists for every requested size, is labelled as synthetic presentation imagery, and visually preserves that validated pattern.
- A two-size delivery includes `size-comparison.png`; labels, colors, and bead counts agree with the two summaries.

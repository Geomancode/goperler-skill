# Output reference

| File | Purpose |
|---|---|
| `pattern.png` | Exact-size RGBA construction pattern, already horizontally mirrored from the input photograph. |
| `preview.png` | Enlarged nearest-neighbor pattern preview. |
| `presentation-pattern.png` | Exact horizontal mirror of `pattern.png`; it therefore matches the input photograph's direction and is authoritative for finished-product imagery. |
| `presentation-preview.png` | Enlarged nearest-neighbor mirror used as the primary effect-image reference. |
| `preview-on-grid.png` | Pattern over checkerboard; distinguishes white beads from empty cells. |
| `distance-preview.png` | Small normal-viewing-distance recognition check. |
| `bead-layout-preview.png` | Deterministic size-labelled circular-bead engineering render made from the exact grid. |
| `effect-standard-hole.png` | Mirrored synthetic handheld result with visible holes. |
| `effect-full-fuse.png` | Mirrored synthetic handheld no-hole/flat-fuse result. |
| `effect-towel.png` | Mirrored synthetic handheld towel-textured result. |
| `effect-textured-mesh.png` | Mirrored synthetic handheld fine mesh/textured result. |
| `effect-color-audit.json` | Exact-cell audit proving all four effects share the presentation cell map, preserve every white highlight, and match input direction. |
| `effect-preview.png` | Required 2×2 contact sheet of the four size-specific finishes. |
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
- `presentation-pattern.png` equals an exact horizontal flip of `pattern.png`.
- `pattern.png`, `grid.png`, `grid.csv`, and `pattern.json.cells` are all mirrored from the input photograph before construction.
- The second mirror into `presentation-pattern.png` returns the finished piece to the input photograph's direction.
- `effect-color-audit.json.ok` is `true`; every white hair/eye highlight coordinate appears in all four effects.
- `bead-layout-preview.png` agrees exactly with the deterministic grid. All four finish images exist for every requested size, use the mirrored presentation orientation, preserve one whole MARD color per bead body, and are labelled as synthetic presentation imagery. `effect-preview.png` contains their 2×2 comparison.
- A two-size delivery includes `size-comparison.png`; labels, colors, and bead counts agree with the two summaries.

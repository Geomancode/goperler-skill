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
| `product-standard-hole.png`, `product-full-fuse.png`, `product-towel.png`, `product-textured-mesh.png` | Four clean finished-product views on a neutral studio card. |
| `product-preview.png` | Optional 2×2 contact sheet, generated only when explicitly requested; never replaces the four individual products. |
| `scene-standard-hole.png`, `scene-full-fuse.png`, `scene-towel.png`, `scene-textured-mesh.png` | Four corresponding photographic hand/workspace mockups. |
| `scene-preview.png` | Optional 2×2 contact sheet, generated only when explicitly requested; never replaces the four individual scenes. |
| `effect-*.png` | Backward-compatible aliases of `scene-*.png`; not a replacement for product outputs. |
| `effect-color-audit.json` | Exact-cell audit proving all eight product/scene images share the presentation cell map, preserve every white highlight, and match input direction. |
| `face-detail.png` | Enlarged face inspection image. |
| `fitted-subject.png` | Designed subject fitted to the target grid before palette mapping. |
| `semantic-design.png` | Visualized body, head, face, and focus regions. |
| `semantic-weight.png` | Cell-level information-priority heat map. |
| `grid.png` | Numbered construction chart with MARD legend. |
| `grid.csv` | Row/column MARD code matrix; empty cell means no bead. |
| `color-counts.csv` | Required count, reserve, and purchase quantity per code. |
| `pattern.json` | Grid, palette references, boxes, design mode, portrait view, and feature anchors. |
| `summary.json` | Validation results, portrait view, and project statistics. |
| `product-size-comparison.png`, `scene-size-comparison.png` | Optional multi-size comparisons generated only when explicitly requested. |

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
- `effect-color-audit.json.ok` is `true`; every white hair/eye highlight coordinate appears in all eight product/scene outputs.
- `bead-layout-preview.png` agrees exactly with the deterministic grid. All four product images and all four scene images exist for every requested size and preserve one whole MARD color per bead body.
- Each finish is delivered as a separate file. Contact sheets and two-size comparison files are absent unless explicitly requested; when present, they remain optional extras and agree with the individual files and summaries.

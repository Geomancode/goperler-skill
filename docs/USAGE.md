# Usage guide

## Recommended workflow

Before starting, supply and validate your own authorized MARD 221 CSV; see [palette import](PALETTE_IMPORT.md). Replace `USER_MARD_221.csv` in all commands with its local path. No CSV means no final MARD conversion and no paid AI prepass.

1. Inspect the source and identify 2–5 recognition anchors.
2. Isolate only the requested subject.
3. For people, create an attractive transparent anime-Q master before palette conversion.
4. Select 52×52 or 78×78 and the permitted color ceiling.
5. Mark the face and signature-object regions.
6. Generate the deterministic pattern.
7. Inspect the normal-distance preview before accepting numerical validation.
8. Build from `grid.png`, `grid.csv`, and `color-counts.csv`.

When both supported sizes are requested, repeat deterministic generation once for each board. Do not resize one finished pattern to impersonate the other board.

## Modes

| Mode | Use case |
|---|---|
| `portrait-cartoon` | Preferred for an approved transparent anime-Q portrait master. |
| `portrait-q` | Deterministic fallback when no art-direction prepass is available. |
| `portrait-pose` | Explicit natural-proportion exception. |
| `semantic` | Pets, food, objects, and already composed subjects. |
| `flat` | Logos, icons, and existing pixel art. |

## Important arguments

| Argument | Meaning |
|---|---|
| `--palette PATH` | Required user-supplied MARD 221 CSV; no bundled fallback. |
| `--grid-size 52|78` | Exact board size. |
| `--max-colors N` | Requested color ceiling; maximum 40. |
| `--exact-colors` | Require the final palette to use exactly the requested number. |
| `--subject-mode cutout|keep` | Use transparent subject only or keep the rectangular image. |
| `--mask PATH` | External white-subject/black-background mask. |
| `--face-box X,Y,W,H` | Face box in original-source coordinates. |
| `--portrait-view front|profile-left|profile-right|back` | Viewing direction. Front validates two eyes, profiles one visible eye, and back validates no face. |
| `--head-box X,Y,W,H` | Optional crown/head-hair anchor for a back view. |
| `--focus-box X,Y,W,H` | Protected accessory or gesture box; repeatable. |
| `--focus-weight N` | Priority of protected regions, usually 5–8. |
| `--accent-color #RRGGBB` | Protect an iconic color. |
| `--require-white-beads` | Reject an output that loses all opaque white construction cells. |

Run `python scripts/make_bead_pattern.py --help` for the full interface.

## Board presets

### 52×52, default compact pattern

```powershell
python scripts/make_bead_pattern.py --palette USER_MARD_221.csv source.png output-52 `
  --grid-size 52 --subject-mode cutout --design-mode semantic `
  --max-colors 20 --require-white-beads
```

### 52×52, detailed portrait

```powershell
python scripts/make_bead_pattern.py --palette USER_MARD_221.csv q-master.png output-52-portrait `
  --grid-size 52 --subject-mode cutout --design-mode portrait-cartoon `
  --portrait-view front `
  --face-box X,Y,W,H --focus-box X,Y,W,H --focus-weight 8 `
  --max-colors 30 --exact-colors --require-white-beads
```

### 78×78, detailed portrait

```powershell
python scripts/make_bead_pattern.py --palette USER_MARD_221.csv q-master.png output-78-portrait `
  --grid-size 78 --subject-mode cutout --design-mode portrait-cartoon `
  --portrait-view front `
  --face-box X,Y,W,H --focus-box X,Y,W,H --focus-weight 8 `
  --max-colors 40 --exact-colors --require-white-beads
```

For a true left-facing profile, replace `--portrait-view front` with `--portrait-view profile-left`; use `profile-right` for its mirror. Profile mode uses one visible-eye catchlight and does not invent a second frontal eye.

For a pure back view use `--portrait-view back`, omit `--face-box`, and optionally provide `--head-box`. Back mode protects the crown/hair silhouette, shoulder line, clothing back, pose, and signature objects without inventing facial features.

## Multi-size product and scene images

Every validated directory first receives deterministic `bead-layout-preview.png` plus `presentation-pattern.png`. Construction files are already mirrored from the input; `presentation-pattern.png` mirrors them once more and therefore matches the input photograph's direction. If a photographic plate is wanted, generate only an empty hand/craft-table background. AI must never redraw the bead subject.

```powershell
python scripts/render_exact_effects.py output-52-portrait --background empty-hand-background.png
python scripts/render_exact_effects.py output-78-portrait --background empty-hand-background.png
```

This creates two separate four-image sets: clean `product-*` finished-product images on a neutral studio card, and photographic `scene-*` hand/workspace mockups. It also creates backward-compatible `effect-*` scene aliases and `effect-color-audit.json`. All eight new outputs use the same presentation cell matrix. A bead body remains one solid MARD base color; holes and brightness-only reflections do not authorize split-color plastic. White hair and eye-highlight cells are mandatory in every image.

Deliver the individual files directly. For each size this means one `grid.png`, four separate `product-*` images, and four separate `scene-*` images. Do not combine the four finishes into one primary image, and do not substitute a hand-held scene for a clean finished-product view.

Only when the user explicitly requests a contact sheet or size comparison, create optional extras:

```powershell
python scripts/make_finish_contact_sheet.py output-52-portrait output-52-portrait/product-preview.png --kind product
python scripts/make_finish_contact_sheet.py output-52-portrait output-52-portrait/scene-preview.png --kind scene
python scripts/make_finish_contact_sheet.py output-78-portrait output-78-portrait/product-preview.png --kind product
python scripts/make_finish_contact_sheet.py output-78-portrait output-78-portrait/scene-preview.png --kind scene
python scripts/make_size_comparison.py output-52-portrait output-78-portrait product-size-comparison.png --source-name product-preview.png
python scripts/make_size_comparison.py output-52-portrait output-78-portrait scene-size-comparison.png --source-name scene-preview.png
```

These optional summaries never replace the individual product or scene files. Never rescale one size to represent the other. Reject any result that is not the full horizontal mirror of the construction grid, does not return to the input direction, loses a white highlight, or contains a mixed-color bead body.

## Fake checkerboard cleanup

If an image generator paints a checkerboard instead of producing a true alpha channel:

```powershell
python scripts/remove_fake_checkerboard.py painted-checker.png transparent.png
```

Inspect light clothes and interior negative spaces after cleanup. Reduce `--outline-close` if the silhouette changes.

## Physical construction

Use dry heat, protective paper, ventilation, and a test swatch. An adult should perform the ironing. No single temperature is guaranteed across irons, boards, bead materials, and batches.

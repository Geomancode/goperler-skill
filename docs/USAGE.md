# Usage guide

## Recommended workflow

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
python scripts/make_bead_pattern.py source.png output-52 `
  --grid-size 52 --subject-mode cutout --design-mode semantic `
  --max-colors 20 --require-white-beads
```

### 52×52, detailed portrait

```powershell
python scripts/make_bead_pattern.py q-master.png output-52-portrait `
  --grid-size 52 --subject-mode cutout --design-mode portrait-cartoon `
  --portrait-view front `
  --face-box X,Y,W,H --focus-box X,Y,W,H --focus-weight 8 `
  --max-colors 30 --exact-colors --require-white-beads
```

### 78×78, detailed portrait

```powershell
python scripts/make_bead_pattern.py q-master.png output-78-portrait `
  --grid-size 78 --subject-mode cutout --design-mode portrait-cartoon `
  --portrait-view front `
  --face-box X,Y,W,H --focus-box X,Y,W,H --focus-weight 8 `
  --max-colors 40 --exact-colors --require-white-beads
```

For a true left-facing profile, replace `--portrait-view front` with `--portrait-view profile-left`; use `profile-right` for its mirror. Profile mode uses one visible-eye catchlight and does not invent a second frontal eye.

For a pure back view use `--portrait-view back`, omit `--face-box`, and optionally provide `--head-box`. Back mode protects the crown/hair silhouette, shoulder line, clothing back, pose, and signature objects without inventing facial features.

## Multi-size effect images

Every validated directory first receives deterministic `bead-layout-preview.png`. Then generate a separate synthetic handheld finished-craft `effect-preview.png` from that size's exact pattern, following `references/craft-photo-rendering.md`. After both effects exist, create the labelled comparison:

```powershell
python scripts/make_size_comparison.py output-52-portrait output-78-portrait size-comparison.png
```

Deliver all three visual files:

- `output-52-portrait/effect-preview.png`
- `output-78-portrait/effect-preview.png`
- `size-comparison.png`

The two effects must be separate image-generation calls. Never rescale one mockup to represent the other board size.

## Fake checkerboard cleanup

If an image generator paints a checkerboard instead of producing a true alpha channel:

```powershell
python scripts/remove_fake_checkerboard.py painted-checker.png transparent.png
```

Inspect light clothes and interior negative spaces after cleanup. Reduce `--outline-close` if the silhouette changes.

## Physical construction

Use dry heat, protective paper, ventilation, and a test swatch. An adult should perform the ironing. No single temperature is guaranteed across irons, boards, bead materials, and batches.

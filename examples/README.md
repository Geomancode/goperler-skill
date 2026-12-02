# Command examples

Replace `USER_MARD_221.csv` with your own authorized palette. No palette data is bundled. See [import instructions](../docs/PALETTE_IMPORT.md).

## Food or object, 52×52 / 20 colors

```powershell
python scripts/make_bead_pattern.py --palette USER_MARD_221.csv food.png output-food `
  --grid-size 52 --subject-mode cutout --design-mode semantic `
  --focus-box X,Y,W,H --focus-weight 8 --max-colors 20
```

## Person, 52×52 / up to 30 colors

```powershell
python scripts/make_bead_pattern.py --palette USER_MARD_221.csv transparent-q-master.png output-person-52 `
  --grid-size 52 --subject-mode cutout --design-mode portrait-cartoon `
  --portrait-view front `
  --face-box X,Y,W,H `
  --focus-box X,Y,W,H --focus-weight 8 `
  --max-colors 30 --exact-colors --require-white-beads
```

## Person, 78×78 / up to 40 colors

```powershell
python scripts/make_bead_pattern.py --palette USER_MARD_221.csv transparent-q-master.png output-person-78 `
  --grid-size 78 --subject-mode cutout --design-mode portrait-cartoon `
  --portrait-view front `
  --face-box X,Y,W,H `
  --focus-box X,Y,W,H --focus-weight 8 `
  --max-colors 40 --exact-colors --require-white-beads
```

Coordinates always refer to the original source image, not the final grid.

Use `--portrait-view profile-left` or `profile-right` for a true side profile. For a pure rear view use `--portrait-view back`, omit `--face-box`, and optionally add `--head-box X,Y,W,H`.

## Compare the two size-specific effects

```powershell
python scripts/make_size_comparison.py `
  output-person-52 `
  output-person-78 `
  size-comparison.png
```

The comparison is an additional delivery. Keep both original synthetic handheld `effect-preview.png` files and both deterministic `bead-layout-preview.png` files.

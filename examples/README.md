# Command examples

## Food or object, 52×52 / 20 colors

```powershell
python scripts/make_bead_pattern.py food.png output-food `
  --grid-size 52 --subject-mode cutout --design-mode semantic `
  --focus-box X,Y,W,H --focus-weight 8 --max-colors 20
```

## Person, 52×52 / up to 30 colors

```powershell
python scripts/make_bead_pattern.py transparent-q-master.png output-person-52 `
  --grid-size 52 --subject-mode cutout --design-mode portrait-cartoon `
  --face-box X,Y,W,H `
  --focus-box X,Y,W,H --focus-weight 8 `
  --max-colors 30 --exact-colors --require-white-beads
```

## Person, 78×78 / up to 40 colors

```powershell
python scripts/make_bead_pattern.py transparent-q-master.png output-person-78 `
  --grid-size 78 --subject-mode cutout --design-mode portrait-cartoon `
  --face-box X,Y,W,H `
  --focus-box X,Y,W,H --focus-weight 8 `
  --max-colors 40 --exact-colors --require-white-beads
```

Coordinates always refer to the original source image, not the final grid.

## Compare the two size-specific effects

```powershell
python scripts/make_size_comparison.py `
  output-person-52 `
  output-person-78 `
  size-comparison.png
```

The comparison is an additional delivery. Keep both original `effect-preview.png` files as well.

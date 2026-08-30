# Troubleshooting

## Face is dirty or noisy

- Use a clean anime-Q art-direction master instead of the original photographic face.
- Reduce photographic texture and keep skin in broad coherent planes.
- Confirm `portrait-cartoon` rather than `flat` mode.
- Use fewer colors if the extra palette is creating isolated skin cells.

## Eyes look crossed or highlights are misplaced

- Confirm the face box tightly covers the facial core.
- On 52×52, each pupil must have one white highlight on the same global lower-left side and row.
- On 78×78, each pupil must contain a matching 2×2 group.
- Reject nose-side mirroring or any highlight outside the detected pupil component.

## White clothes disappear

- Verify the source has a real alpha channel instead of a painted checkerboard.
- Run `remove_fake_checkerboard.py` if needed.
- Use `--require-white-beads`.
- Inspect `preview-on-grid.png`; white cells should be solid, empty cells checkerboard.

## Subject is too small

- Crop unused scenery with `--source-crop`.
- Provide `--face-box` explicitly.
- For photos, build a Q master with a larger but balanced head before mapping.

## Signature object disappears

- Add one or more `--focus-box` arguments around the object.
- Increase `--focus-weight` toward 8.
- Use `--accent-color` for an iconic object color.

## Wrong physical colors

HEX values are only screen approximations. Use a calibrated photograph or measured CSV from the actual bead batch with `--palette`.


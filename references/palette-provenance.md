# MARD 291 palette provenance

## Status

The bundled CSV is a **screen-reference palette**, not an official spectrophotometer measurement of physical MARD beads. It contains 291 codes: the common 221-color A–H/M range plus P/Q/R/T/Y/ZG extensions.

## Sources checked on 2026-08-27

- `https://github.com/moirakk/bead-pattern-studio` — machine-readable MARD 291 table and palette-format notes.
- `https://www.pixel-beads.com/mard-bead-color-chart` — independent 291-code screen reference.
- `https://heybead.com/bead-colors` — independent 291-code listing.
- `https://resprite.fengeon.com/docs/resources/palettes` — downloadable 291-swatch palette and explicit physical-color warning.

The public tables agree on the 291-code structure but sometimes differ by small RGB values. The bundled CSV follows the Bead Pattern Studio table and records every entry as `screen-reference`.

## Accuracy policy

- State in every output that HEX values approximate display color.
- Expect variation from lighting, camera white balance, monitor calibration, material, finish, and manufacturing batch.
- For a production commission, photograph a physical MARD card beside a neutral gray reference under controlled high-CRI light, or measure each bead swatch with a colorimeter/spectrophotometer.
- Replace the bundled CSV with the measured palette using `--palette`; keep the same unique `code,name,hex` fields.
- Do not silently combine transparent, fluorescent, glitter, pearl, or glow colors with ordinary solid colors unless their appearance was measured under the intended backing and illumination.

## Rights and attribution

MARD is a third-party brand and color-code system. This personal skill is not affiliated with or endorsed by MARD. Confirm the rights and terms of any palette dataset before redistributing it or offering a commercial hosted service.

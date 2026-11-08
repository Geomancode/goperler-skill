# MARD 221 standard screen-reference palette provenance

## Status

The default CSV is `mard-221-screen-reference.csv`, a **standard-range screen-reference palette**, not an official manufacturer-certified RGB standard or spectrophotometer measurement of physical MARD beads. Its 221 entries are the existing versioned table's A–H/M subset: A26, B32, C29, D26, E24, F25, G21, H23, M15. RGB values are preserved from that source so the palette change does not silently change the remaining colors. P/Q/R/T/Y/ZG extensions are excluded. H2 (user-supplied white) is the reserved near-white; T1 is not available in this palette.

The 221-code range was independently checked on 2026-11-08 against https://github.com/HansBug/pindou-color-data/blob/main/mard-221-github/README.md . Public 221 tables differ in RGB values; this range check is not a claim that their RGB values are identical. The historical 291 CSV remains only for explicit reproduction with `--palette`; it is no longer the default.

## Sources checked on 2026-08-27

- `https://github.com/moirakk/bead-pattern-studio` — machine-readable MARD 291 table and palette-format notes.
- `https://www.pixel-beads.com/mard-bead-color-chart` — independent 291-code screen reference.
- `https://heybead.com/bead-colors` — independent 291-code listing.
- `https://resprite.fengeon.com/docs/resources/palettes` — downloadable 291-swatch palette and explicit physical-color warning.

The historical public tables agree on the 291-code structure but sometimes differ by RGB values. Both the legacy CSV and the new 221-entry standard-range subset follow the Bead Pattern Studio RGB table and record every entry as `screen-reference`.

## Accuracy policy

- State in every output that HEX values approximate display color.
- Expect variation from lighting, camera white balance, monitor calibration, material, finish, and manufacturing batch.
- For a production commission, photograph a physical MARD card beside a neutral gray reference under controlled high-CRI light, or measure each bead swatch with a colorimeter/spectrophotometer.
- Replace the bundled CSV with the measured palette using `--palette`; keep the same unique `code,name,hex` fields.
- Do not silently combine transparent, fluorescent, glitter, pearl, or glow colors with ordinary solid colors unless their appearance was measured under the intended backing and illumination.

## Rights and attribution

MARD is a third-party brand and color-code system. This personal skill is not affiliated with or endorsed by MARD. Confirm the rights and terms of any palette dataset before redistributing it or offering a commercial hosted service.

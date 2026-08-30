# Palette accuracy and licensing

## Accuracy

The bundled MARD 291 CSV is a screen reference, not an official spectrophotometric measurement. Camera white balance, display calibration, plastic finish, lighting, backing, and manufacturing batches can all change appearance.

For production work:

1. Photograph a physical color card beside a neutral gray target under controlled high-CRI light, or measure bead swatches.
2. Create a CSV with unique `code,name,hex` fields.
3. Pass it with `--palette PATH`.
4. Keep the palette version with archived project outputs.

## Licensing and trademarks

- MARD is a third-party brand and color-code system.
- This project is not affiliated with or endorsed by MARD.
- The project's MIT License applies to original code and documentation, not automatically to third-party datasets or trademarks.
- Verify palette-data rights before making a public fork, redistributing data, or operating a commercial service.
- A measured palette created from materials you own is the safest production source.

## Current provenance note

The screen-reference table was cross-checked against public listings documented in `references/palette-provenance.md`. Public agreement does not make screen HEX values official physical measurements.


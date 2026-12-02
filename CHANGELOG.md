# Changelog

## Open-source preparation — 2026-12-02

- Removed bundled 221/291 color datasets; requires a user-authorized MARD 221 CSV.
- Added strict CSV import validation, synthetic-only fixtures, and bilingual import instructions.
- Optional service validates BEAD_PALETTE_PATH before downloading photos or invoking AI.
- Original core code and prompts are available under MIT; private data and credentials are excluded.


## 1.8.0 - 2026-09-02

- Added an authenticated private REST and Streamable HTTP MCP service.
- Added optional GPT Image 2 art direction followed by the existing deterministic dual-size generator.
- Added short-lived job storage, immediate source/master deletion, explicit deletion, ZIP downloads, and SHA-256 manifests.
- Added service/container documentation and an end-to-end dual-size service smoke test.

## 1.7.1

- Made each of the four clean products and four photographic scenes a separate required deliverable.
- Made contact sheets and multi-size comparison images opt-in only; they can never replace the individual files.

## 1.7.0

- Split presentation deliverables into clean `product-*` finished-product images and matching `scene-*` photographic mockups for every ironing style and size.
- Added separate `product-preview.png`, `scene-preview.png`, `product-size-comparison.png`, and `scene-size-comparison.png` outputs.
- Extended exact-cell auditing across all eight product/scene variants while retaining legacy `effect-*` scene aliases.

## 1.6.0

- Changed orientation flow so construction charts are mirrored from the input photograph and the once-flipped finished piece matches the input direction.
- Added `render_exact_effects.py`, which locks all four finish subjects to one presentation cell map and MARD assignment instead of allowing image generation to redraw the craft.
- Added `effect-color-audit.json` with presentation hash, white-cell coordinates, direction assertions, and one-bead-one-base-color guarantees.
- Required every white hair and eye-highlight bead to appear in all four finish variants.

## 1.5.1

- Corrected towel-ironing art direction from generic embossing to a hole-free, continuous, extremely short irregular fiber nap.
- Added explicit rejection of worm-like grooves, pebble bumps, donut rings, regular mesh, glossy candy beads, and cross-cell lint contamination in towel-finish mockups.

## 1.5.0

- Added deterministic `presentation-pattern.png` and `presentation-preview.png` exports as exact horizontal mirrors of the construction design.
- Made four finished-product styles mandatory per requested size: standard-hole, full-fuse, towel texture, and fine textured mesh.
- Added the one-bead-one-color rejection contract: a physical bead body may never contain split palette colors or painted facial marks.
- Redefined `effect-preview.png` as the labelled 2×2 finish comparison for that size.

## 1.3.0 - 2026-09-01

- Redefined `effect-preview.png` as the required synthetic handheld finished-craft presentation requested by the user.
- Renamed the deterministic circular-bead engineering render to `bead-layout-preview.png`.
- Added `--portrait-view back` and optional `--head-box` with no-face validation for pure rear views.
- Kept separate front paired-eye and left/right profile single-visible-eye validation.
- Required independent finished-craft effect generation for 52×52 and 78×78 instead of resizing one mockup.

## 1.2.0 - 2026-09-01

- Added `--portrait-view front|profile-left|profile-right`.
- Added single-visible-eye semantic protection, catchlight placement, and profile-specific validation.
- Prevented profile portraits from inventing or requiring a second frontal eye from hair or shadow.
- Added profile-aware face-width and head/body validation while preserving the existing frontal-pair rules.

## 1.1.0 - 2026-09-01

- Added mandatory `effect-preview.png` generation for every 52×52 and 78×78 output.
- Added `make_size_comparison.py` for a labelled side-by-side 52×52 versus 78×78 effect image.
- Required multi-size deliveries to include both individual effect images and the combined comparison.
- Required separate size-locked synthetic craft mockups when multi-size photographed presentation is requested.

## 1.0.0 - 2026-08-30

- Published the complete Codex Skill and deterministic pattern generator.
- Added 52×52 and 78×78 board support.
- Added MARD 291 screen-reference palette mapping with color-count ceilings.
- Added anime-Q portrait art direction, identity/pose weighting, and white-garment preservation.
- Added scale-specific eye-catchlight rules: one shared-direction lower-left bead per eye at 52×52 and a compact 2×2 group per eye at 78×78.
- Added construction PNG/CSV/JSON exports, bead counts, validation, and checkerboard-background repair.
- Added privacy, palette provenance, installation, usage, troubleshooting, and contribution documentation.

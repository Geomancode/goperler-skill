# Render a Photographed Finished Fuse-Bead Craft

Use this stage after every requested 52×52 or 78×78 MARD pattern has passed deterministic validation. Every size receives two separate four-image sets: clean finished-product views and photographic scene mockups. The scene images are synthetic presentation imagery; `pattern.png`, `grid.csv`, and `color-counts.csv` remain authoritative.

## Input roles

- `pattern.json` and `presentation-pattern.png` are the only subject authority. Construction cells have already been horizontally mirrored from the input photograph. `presentation-pattern.png` mirrors them once more, so the finished piece matches the input direction.
- The original content photograph is an identity and direction audit only. It is never a texture source for the bead object.
- An optional real fuse-bead reference controls only hand scale, bead material, lighting, depth of field, and lifestyle background.

Never ask image generation to redraw the bead character. It will vary white hair highlights, eye highlights, silhouette cells, and local colors across finishes. Use image generation only to make an **empty** hand/workspace background plate, then run `scripts/render_exact_effects.py` to composite the exact grid.

## Background-plate generation prompt

```text
Use case: empty product-mockup background plate
Asset type: square close-range phone photograph
Primary request: Show a natural empty open palm or clear support area above an ordinary indoor craft table. Leave the central area unobstructed for later compositing. Do not create, draw, hold, or imply any fuse-bead object, character, charm, grid, logo, or text.
Scene/backdrop: softly blurred bead trays, tweezers, furniture, or wood surface; photographic background, shallow depth of field.
Composition/framing: square 1:1, close-up, natural hand scale and finger count, palm/support fully visible, no object covering the center.
Lighting/mood: direct phone flash or bright indoor light, mild phone noise, realistic skin and tabletop shadows.
Avoid: any bead character, pixel art, patterned object, extra fingers, text, watermark, copied content-photo scenery, or sharp competing background detail.
Output intent: an empty photographic plate only; the exact bead subject will be composited deterministically afterward.
```

## Required finish set

Generate these four finishes independently for every requested board size. Their grid, outline, palette assignment, orientation, and bead count must be identical.

1. `standard-hole` — regular light/medium fuse; round central holes remain clearly open.
2. `full-fuse` — flat no-hole face; bead boundaries remain faintly readable, but holes are closed and the surface is smooth rather than liquid or resin-like.
3. `towel` — true towel-ironed face with a continuous, hole-free, extremely short irregular fiber nap; do not replace it with generic embossing or change the bead colors.
4. `textured-mesh` — bath-towel/glitter-mesh-style embossed face with a restrained, regular fine texture; do not add glitter colors unless the inventory explicitly contains a glitter finish.

Export every finish in two distinct presentation layers:

1. `product-*.png` — clean, unobstructed finished product centered on a restrained neutral studio card. No hand, bead tray, craft room, source scenery, text, or decorative prop may compete with the object.
2. `scene-*.png` — the exact same finished product composited into a photographic hand/workspace setting. The cell map, colors, white highlights, scale-specific detail, and direction must not change.

Deliver all four clean products and all four scenes as separate image files. Do not assemble them by default. If the user explicitly requests a contact sheet, `product-preview.png` and `scene-preview.png` may be generated as optional extras; labels belong in contact-sheet margins, never on the craft. A contact sheet never replaces the individual files. Do not use one finish as a resized or filtered substitute for another.

For `effect-towel.png`, model 毛巾烫 as a hole-free fused face that was softened against a dry cotton terry towel and peeled away. The result is continuous matte plastic with a dense, extremely short, irregular fiber nap: subtly flocked or plush at macro distance, with occasional tiny uneven lint tufts and a very slight fuzzy silhouette halo. At normal distance, the original stepped color blocks remain crisp. This is a surface nap, not an emboss. Reject worm-like grooves, pebble or bubble bumps, donut rings, regular mesh, waffle diamonds, open holes, glossy candy beads, felt fabric replacement, or long hair-like fibers. Every microscopic fiber over a cell inherits that cell's single MARD color; never let pale lint contaminate dark regions or soften a color boundary.

## Mirror and one-bead-one-color contract

- Construction files are the input photograph's complete horizontal mirror. All finished-product images use `presentation-pattern.png`, the second complete mirror, so the finished piece matches the input photograph. Never mirror only the face, accessory, writing, or one panel.
- One occupied construction cell maps to one physical bead. The whole plastic wall of that bead uses exactly the single MARD color assigned to that cell.
- A bead may have brightness-only shading, a specular highlight, a central hole, or an embossed surface. These optical effects must not create a second palette hue or a painted motif inside the bead body.
- A dark hole is empty space seen through the bead, not a black sector painted on the plastic. Keep the hole centered and wholly enclosed by the bead wall in the standard-hole view.
- Reject half-and-half beads, pie-slice color splits, black/white eye marks painted across a skin or hair bead, colored rims that borrow from a neighbour, and any bead whose body represents two cells. Eyes, highlights, mouth, and outlines must be built from whole separate beads.
- At inspection zoom, trace every facial bead, every white hair/eye highlight, and every boundary bead back to exactly one cell in `presentation-pattern.png`. The four finishes must share the same cell map and MARD assignment. If `effect-color-audit.json.ok` is not true, never describe the results as validated.

## Execution

1. Generate at most an empty photographic background plate with the built-in image tool. Never include the bead subject in that request.
2. Run `python scripts/render_exact_effects.py OUTPUT_DIRECTORY --background BACKGROUND.png` separately for every requested size.
3. Require `effect-color-audit.json.ok: true`, `all_product_and_scene_variants_use_identical_cell_map: true`, `all_finishes_preserve_every_white_highlight_cell: true`, and `presentation_matches_input_direction: true`.
4. Never derive the 78×78 subject by resizing the 52×52 subject or vice versa.

## Rejection checks

Reject and regenerate if any condition holds:

- The silhouette, pose, head/body proportion, aligned eyes, signature object, or major color blocks differ materially from the validated pattern.
- The craft is not the exact horizontal mirror of the construction grid.
- The craft does not match the input photograph's direction after that complete mirror.
- A white hair highlight, eye catchlight, sclera cell, or other light construction cell is missing, added, or moved in any finish.
- Any bead body contains two palette colors, a split-color sector, a neighbouring color, or a painted facial mark. Reject even when the overall image looks attractive.
- A towel-finish result reads as embossed grooves, bumpy melted beads, regular mesh, visible donut holes, or ordinary smooth full-fuse rather than a continuous short irregular fiber nap.
- Beads look like large tiles, square pixels, LEGO studs, embroidery, resin, or a smooth 3D render.
- The hand has implausible anatomy or scale, covers a key identity anchor, or becomes a second subject.
- The background is pixelated, gridded, copied from the content photo, or sharper than the craft.
- New colors, writing, accessories, holes, limbs, or characters appear.
- The object looks physically impossible to fuse or hang.

When delivering, list each `product-*` and `scene-*` file separately. Mention `product-preview.png` or `scene-preview.png` only if the user explicitly requested and received those optional sheets. Direct construction back to `grid.png`, `grid.csv`, and `color-counts.csv`. Call `bead-layout-preview.png` the deterministic engineering preview, not either finished presentation layer.

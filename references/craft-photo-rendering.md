# Render a Photographed Finished Fuse-Bead Craft

Use this stage after every requested 52×52 or 78×78 MARD pattern has passed deterministic validation. Every size receives four finished-product views plus `effect-preview.png`, a 2×2 contact sheet of those views. The photos are synthetic presentation imagery; `pattern.png`, `grid.csv`, and `color-counts.csv` remain authoritative.

## Input roles

- Image 1 — validated `presentation-preview.png` or `presentation-pattern.png`: highest-priority geometry, silhouette, pose, viewing direction, applicable facial placement, signature objects, and dominant color blocks. This file is an exact horizontal mirror of the construction pattern and is the only allowed orientation for every finished-product image.
- Image 2 — original content photograph: identity, pose, quantity relationships, hairstyle/fur, clothing, and accessory verification only. Do not copy its scenery.
- Image 3 — optional real fuse-bead photo reference: material scale, visible holes, heat fusion, hand interaction, lighting, depth of field, and lifestyle background only. Never copy its person, clothing, palette, hand pose, or composition.

If only the content photograph exists, first create and validate the deterministic pattern. Do not ask image generation to invent the construction design and the product photo in one uncontrolled step.

## Normalized generation prompt

```text
Use case: product-mockup
Asset type: synthetic finished-craft presentation photo
Primary request: Photograph a real, newly completed flat fuse-bead charm that physically reproduces Image 1. Lock Image 1's stepped silhouette, pose, proportions, aligned facial features, quantity relationships, signature objects, and dominant MARD color blocks. Image 2 is identity/pose evidence only. If Image 3 exists, borrow only its bead material and casual phone-photography cues.
Scene/backdrop: ordinary indoor craft setting with softly blurred bead trays, tools, furniture, or wood surface; the background is photographic and never converted into a bead grid.
Subject: the single validated size-specific fuse-bead design, occupying most of the frame, held naturally from below or the side, pinched or supported. For a back view, show exactly the validated rear silhouette and never invent a face.
Style/medium: photorealistic close-range phone photograph of a handmade fuse-bead object, not digital pixel art.
Composition/framing: square 1:1, one image, close-up, full charm visible, sharp focus on the craft, natural hand scale and finger count, shallow depth of field.
Lighting/mood: direct phone flash or bright indoor light; realistic plastic reflections, tiny cast shadows, mild phone noise, and uneven specular points.
Materials/textures: dense fine grid of many small round thermoplastic fuse beads; each bead edge and central hole remains discernible; lightly heat-fused into a continuous but imperfect flat plane; stair-stepped one-bead edge, slight fusion variation, subtle side thickness. Use selective dark one-bead contours and compressed flat color steps, not continuous gradients.
Constraints: preserve the exact subject design from Image 1; for people, preserve the validated oversized Q head and compressed short body rather than restoring natural adult anatomy. Preserve the declared view: paired aligned eyes for `front`, one visible eye for a profile, and no face for `back`. Retain 2–5 identity anchors; keep the signature object attached in the correct place; keep the craft sharply focused. Add glitter, pearl, transparent, or translucent sparkle only if explicitly requested or represented by the planned inventory.
Avoid: large beads, coarse grid, fuzzy silhouette, overall blur, low-resolution mosaic, digital pixel art, vector art, cross-stitch, fabric, LEGO, resin acrylic, metal badge, 3D figurine, smooth curves replacing stepped edges, photorealistic skin or hair inside the bead object, continuous photographic shading, text, watermark, extra limbs, extra fingers, unrelated characters, second subject, copied reference composition, or a pixelated background.
Output intent: a convincing synthetic photo of the physically buildable pattern, suitable for presentation but never for counting or construction.
```

## Required finish set

Generate these four views independently for every requested board size. Their grid, outline, palette assignment, orientation, and bead count must be identical; only the surface finish and scene may change.

1. `effect-standard-hole.png` — regular light/medium fuse; round central holes remain clearly open.
2. `effect-full-fuse.png` — flat no-hole face; bead boundaries remain faintly readable, but holes are closed and the surface is smooth rather than liquid or resin-like.
3. `effect-towel.png` — true towel-ironed face with a continuous, hole-free, extremely short irregular fiber nap; do not replace it with generic embossing or change the bead colors.
4. `effect-textured-mesh.png` — bath-towel/glitter-mesh-style embossed face with a restrained, regular fine texture; do not add glitter colors unless the inventory explicitly contains a glitter finish.

Assemble the four labelled results into `effect-preview.png`. Labels belong in the contact-sheet margin, never on the craft. Do not use one finish as a resized or filtered substitute for another.

For `effect-towel.png`, model 毛巾烫 as a hole-free fused face that was softened against a dry cotton terry towel and peeled away. The result is continuous matte plastic with a dense, extremely short, irregular fiber nap: subtly flocked or plush at macro distance, with occasional tiny uneven lint tufts and a very slight fuzzy silhouette halo. At normal distance, the original stepped color blocks remain crisp. This is a surface nap, not an emboss. Reject worm-like grooves, pebble or bubble bumps, donut rings, regular mesh, waffle diamonds, open holes, glossy candy beads, felt fabric replacement, or long hair-like fibers. Every microscopic fiber over a cell inherits that cell's single MARD color; never let pale lint contaminate dark regions or soften a color boundary.

## Mirror and one-bead-one-color contract

- Construction files use the pegboard placement orientation. All finished-product images use `presentation-pattern.png`, which is the exact horizontal mirror. Never mirror only the face, accessory, writing, or one panel; mirror the complete occupied grid.
- One occupied construction cell maps to one physical bead. The whole plastic wall of that bead uses exactly the single MARD color assigned to that cell.
- A bead may have brightness-only shading, a specular highlight, a central hole, or an embossed surface. These optical effects must not create a second palette hue or a painted motif inside the bead body.
- A dark hole is empty space seen through the bead, not a black sector painted on the plastic. Keep the hole centered and wholly enclosed by the bead wall in the standard-hole view.
- Reject half-and-half beads, pie-slice color splits, black/white eye marks painted across a skin or hair bead, colored rims that borrow from a neighbour, and any bead whose body represents two cells. Eyes, highlights, mouth, and outlines must be built from whole separate beads.
- At inspection zoom, trace every facial bead and every boundary bead back to exactly one cell in `presentation-pattern.png`. If the model cannot preserve this rule, regenerate; never describe the result as validated.

## Execution

- Use the built-in image generation tool by default and create one square result per finish per size. Never derive the 78×78 effect by resizing the 52×52 image or vice versa.
- If the user explicitly requires CLI/model control with `gpt-image-2`, follow the imagegen skill's fallback workflow; use one square image and final-quality settings. Do not imply that built-in mode exposes a model selector.
- Iterate with one targeted correction at a time and repeat the locked invariants on every edit.

## Rejection checks

Reject and regenerate if any condition holds:

- The silhouette, pose, head/body proportion, aligned eyes, signature object, or major color blocks differ materially from the validated pattern.
- The craft is not the exact horizontal mirror of the construction grid.
- Any bead body contains two palette colors, a split-color sector, a neighbouring color, or a painted facial mark. Reject even when the overall image looks attractive.
- A towel-finish result reads as embossed grooves, bumpy melted beads, regular mesh, visible donut holes, or ordinary smooth full-fuse rather than a continuous short irregular fiber nap.
- Beads look like large tiles, square pixels, LEGO studs, embroidery, resin, or a smooth 3D render.
- The hand has implausible anatomy or scale, covers a key identity anchor, or becomes a second subject.
- The background is pixelated, gridded, copied from the content photo, or sharper than the craft.
- New colors, writing, accessories, holes, limbs, or characters appear.
- The object looks physically impossible to fuse or hang.

When delivering, state explicitly that `effect-preview.png` is a generated presentation mockup and direct construction back to `grid.png`, `grid.csv`, and `color-counts.csv`. Call `bead-layout-preview.png` the deterministic engineering preview, not the finished-product effect.

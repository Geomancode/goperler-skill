---
name: make-52x52-bead-pattern
description: Use when turning photographs or isolated subjects into MARD 221 fuse-bead patterns, construction charts, bead counts, or size-specific finished-product and scene previews, including Q-style portraits and 52×52 or 78×78 boards.
---

# Design a 52×52 or 78×78 MARD Bead Pattern

Treat this as pixel-art character design followed by engineering validation. Do not uniformly shrink and quantize the whole image. Allocate the chosen grid's information budget according to what makes the subject recognizable.

## Required user palette

Before any paid image-generation step, obtain the user's authorized MARD 221 CSV and validate it. This repository distributes no palette data and has no default palette or automatic download. If no CSV is available, ask the user to provide one; do not invent HEX values or substitute test fixtures. See [palette import](docs/PALETTE_IMPORT.md) for schema and validation. Every generator call must include `--palette USER_MARD_221.csv`, replacing the placeholder with the user's private local file. The optional hosted service uses the operator's `BEAD_PALETTE_PATH` instead.

## Visual hierarchy

Apply this priority order before color accuracy:

1. Identity anchors: eyes, eyebrows, mouth, glasses, hairstyle, facial silhouette, animal eyes/nose, logo glyphs.
2. Signature elements requested by the user: a red bag, hat, instrument, food bowl, distinctive clothing, pose, or gesture.
3. Outer silhouette and major light/dark masses.
4. Supporting clothing/body/object planes.
5. Texture, small folds, background decoration, and photographic noise.

Spend cells and colors on levels 1–2. Merge or omit levels 4–5 when they compete with identity. A tiny important eye may remain one deliberately placed bead while a larger unimportant fabric gradient may become one flat color.

Treat beauty at the final bead scale as a hard constraint, not a side effect of accurate conversion. Judge the nearest-neighbor preview and the normal-distance preview as finished pixel art. A technically valid pattern that looks awkward, muddy, harsh, cross-eyed, moustached, or visually noisy must be rejected.

## Choose the design mode

- `portrait-cartoon`: preferred default after the mandatory art-direction prepass has rebuilt a photographed person as a polished anime-Q illustration. Preserve the approved head/body balance, expressive face, pose, hair flow, clothing, gesture, and signature objects without changing anatomy a second time.
- `portrait-q`: deterministic fallback only when an art-direction prepass is unavailable. Enlarge the head moderately around the neck anchor and shorten the body without making it a toy brick, stick figure, or bobble head.
- `portrait-pose`: use only when the user explicitly requests natural human proportions, documentary fidelity, or no chibi/Q transformation. Preserve anatomy with isotropic fitting and use the simpler bead-icon face.
- `semantic`: default for pets, food, objects, and already well-composed portraits. Preserve important edges and any supplied face, focus, or accent regions without changing proportions.
- `flat`: use only for logos, icons, existing pixel art, or when the user explicitly wants mechanically faithful global quantization.

Use an anime-Q art-direction prepass followed by `portrait-cartoon` for people even when the user does not say “Q版”. Use `portrait-q` only as the fallback. Never silently return to a naturally proportioned miniature adult, and never equate Q版 with an oversized head attached to a featureless body.

For the opt-in `portrait-pose` mode, use the source photograph itself as the anatomy and pose authority. Do not bundle or reuse a previous user's portrait as a style reference.

## Art-direction prepass for portraits

For every photographed person, use an image-generation/editing pass before deterministic bead mapping unless the user explicitly supplies an approved Q illustration:

1. Create a genuinely transparent isolated character master. Verify an actual alpha channel; reject a painted checkerboard, white rectangle, halo, or shadow posing as transparency.
2. Preserve identity, pose, head tilt, shoulder line, arm/hand placement, hair length, clothing silhouette, skin family, face direction, and signature objects. Rebuild the proportions, not the pose: do not replace the source gesture with a generic front-facing doll.
3. Build the reference-style anime-Q hierarchy according to view: frontal and three-quarter faces use two large paired almond-shaped eyes; a true profile uses one anatomically visible eye and no invented second eye; a pure back view uses no face at all and instead protects crown shape, hair silhouette/parting, shoulder line, clothing back, and pose. Use the simpler bead-icon face only in the opt-in `portrait-pose` mode.
4. Use broad flat color families and clean silhouette boundaries. Design the face completely in this prepass: keep the approved eye shapes, pupils, highlights, brows, nose cue, mouth, and jaw as coherent low-detail planes that survive the requested grid reduction. Use a small controlled skin family rather than noisy photographic shading. Avoid skin texture, random speckles, glow, scenery, and text.
5. Keep the head around 38–50% of occupied character height for a half-body composition. Preserve enough shoulder, torso, arm, hand, garment, and prop area that the pose remains the second reading after the face. Reject a generic doll pose, giant bobble head, tiny stick body, merely enlarged photographic face, or generic emoji face.

Treat this generated image as an art-direction master, never as the construction chart. The content photograph controls identity, pose, clothes, objects, and colors; a style reference controls only Q proportions, facial treatment, hair grouping, and visual hierarchy. Use `portrait-cartoon` after validating that master. Do not feed a textured photographic face directly into final palette quantization.

## Natural-proportion exception

Use this only when the user explicitly asks to keep natural human proportions:

1. Keep a single isotropic subject scale. Do not independently widen, shorten, or enlarge body parts.
2. Preserve the silhouette inflections that encode the pose: head tilt, shoulder height difference, bent elbow, hand location, waist direction, skirt/pants flare, lifted foot, or leaning axis.
3. Let the head remain proportional to the extracted body. A small 5–15% artistic enlargement is acceptable only in the prepass when it does not change the perceived pose.
4. Allocate face cells economically: one- or two-cell-wide vertical eyes, symmetric cheek blocks, one optional mouth cell, flat skin, and a clean hair boundary. Readability comes from placement and contrast, not large anime eyes.
5. Simplify clothing into two to four dominant color planes while retaining openings, sleeve lengths, waist transitions, and garment boundaries that explain the pose.

## Anime-Q information budget

For every full- or half-body photographed person, recompose the character as three linked layers before grid conversion:

1. **Head and face:** enlarge moderately around the neck anchor. The head is the primary identity canvas and should receive about 18–24 cells of facial width on 52×52 or 27–36 cells on 78×78 for designed eyes, brows, nose, mouth, jaw, bangs, and hair silhouette.
2. **Body and pose:** shorten anatomy while keeping substantial shoulders, torso, arms/hands, clothing silhouette, and center of gravity. For a half-body character, aim for roughly 42–55% of occupied cells outside the head/hair region. Preserve limb direction and recognizable hand gestures; discard tiny seams and photographic folds before discarding pose geometry.
3. **Signature objects:** protect separately with focus weighting. Preserve their silhouette, attachment to the body, dominant color, and one or two distinguishing marks even when the body is compressed.

For a pre-art-directed master, judge the approved composition directly and do not rescale anatomy again. For deterministic `portrait-q` fallback, start near `--head-scale 1.45–1.60 --body-scale 0.94–0.98 --body-height-scale 0.78–0.84`, then inspect the normal-distance preview. The head/hair region should usually occupy about 45–58% of occupied cells, with at least 40% left for body, pose, clothing, hands, and accessories. Never let the head erase shoulders, hand gestures, hairstyle flow, or signature objects.

The final hierarchy should read at three viewing distances: expressive eyes and attractive face first; hairstyle and gesture second; clothing and signature objects third. “Q版” means a polished anime character adaptation, not a LEGO-like body, generic emoji face, or a large photographic head pasted onto a uniformly shrunken body.

## Required workflow

1. Confirm the board size and standard MARD 221-color screen-reference palette. Use `--grid-size 52` or `--grid-size 78`. Default to no more than 20 colors; permit a 52×52 ceiling up to 30 and a 78×78 ceiling up to 40 only when explicitly requested.
2. Inspect the source and write a one-sentence design brief naming the subject, 2–5 identity anchors, requested signature objects, and details that may be discarded.
3. Isolate only the requested subject(s): use source alpha, a precise mask, or `rembg`. For an aesthetic portrait, create and inspect the art-direction master first. Do not silently retain a cluttered background.
   - if an image generator paints a checkerboard instead of returning real alpha, run `scripts/remove_fake_checkerboard.py INPUT OUTPUT` and inspect the result;
   - this helper seals only tiny outline breaks, removes bright near-neutral pixels connected to the image border, and fills subject interiors enclosed by the repaired contour. This keeps white clothes and accessories opaque while leaving genuine arm/body negative space transparent. If closing changes the silhouette, rerun with a smaller odd `--outline-close` value.
   - reject the cutout if a white/light garment, torso panel, strap, tie, hand, or accessory contains a background-colored channel or a large missing patch. Regenerate the cutout with a closed subject contour; never fill a lost garment with sampled checkerboard colors.
   - for a verified binary-alpha portrait cutout, use the default low cell threshold (`--alpha-threshold 32`) so thin sleeves, straps, white garment edges, and limb contours survive grid reduction. Raise it only when visual inspection shows a real halo.
4. For a portrait:
   - first create or receive an approved anime-Q art-direction master, then choose `portrait-cartoon` as the preferred default;
   - choose `portrait-q` only as a deterministic fallback when the art-direction prepass is unavailable;
   - choose `portrait-pose` only when the user explicitly requests natural proportions or rejects Q/chibi anatomy;
   - crop away low-priority legs, empty space, or scenery with `--source-crop` when a full figure would make the face narrower than 12 cells;
   - locate the facial core and pass `--face-box x,y,width,height` when automatic detection is uncertain;
   - use `--portrait-view front` for frontal/ordinary three-quarter faces, `profile-left` or `profile-right` for true side profiles, and `back` for a pure rear view with no visible face;
   - in `back` mode, omit `--face-box`; optionally pass `--head-box x,y,width,height` when the automatic crown/head-hair anchor is unsuitable;
   - in `portrait-pose`, target a facial-core width of at least 10 cells and prefer 11–15; do not sacrifice the body pose merely to reach a larger face;
   - in anime-Q modes, target a facial-core width of 18–24 cells on 52×52 or 27–36 on 78×78; reject below 16 or 24 respectively;
   - always use explicit head/body scaling in `portrait-q`; never use those flags in the natural-proportion `portrait-pose` exception;
   - preserve at least one body/pose cue and every user-requested signature item;
   - use `--focus-box` for signature objects, `--focus-weight 5–8` to protect their geometry, and `--accent-color` for an iconic color.
5. Run `python scripts/make_bead_pattern.py` with the validated user-provided `--palette USER_MARD_221.csv`.
   - keep empty cells transparent;
   - keep every white/light region enclosed by the subject silhouette opaque so it maps to an actual MARD white or light bead;
   - use `preview-on-grid.png` and the gray-checker empty cells in `grid.png` to verify that white beads are never confused with background holes.
6. Inspect `distance-preview.png` first, then `preview.png`, `face-detail.png`, `semantic-design.png`, `semantic-weight.png`, `grid.png`, and `summary.json`. Decide whether the result is attractive before reading its numerical validations.
7. Revise crop, face box, head scale, focus box, or accent weight if an identity anchor is unclear. Do not repair a structurally weak design with random one-cell noise.
8. After each deterministic pattern passes validation, verify the two-stage direction contract: `pattern.png`, `grid.csv`, and `pattern.json.cells` are already the complete horizontal mirror of the input photograph; `presentation-pattern.png` is the exact horizontal mirror of that construction pattern and therefore returns to the input direction. Never mirror only the face or an accessory.
9. Read `references/craft-photo-rendering.md`. Image generation may create only an empty hand/workspace background plate; it must not redraw the bead subject. Run `scripts/render_exact_effects.py OUTPUT_DIRECTORY --background BACKGROUND.png`. For each of standard-hole, full-fuse, true short-nap towel, and textured-mesh, export both a clean isolated `product-*` image and a photographic `scene-*` image. Both layers must use the identical presentation cell matrix. Require `effect-color-audit.json.ok: true`. Every white hair/eye highlight cell must occur in all eight outputs; no bead body may contain a split color or painted facial mark.
10. Keep every finish as its own image. Do not assemble the four clean products or the four scene mockups into a contact sheet by default. Use `scripts/make_finish_contact_sheet.py` or `scripts/make_size_comparison.py` only when the user explicitly requests a summary sheet or size comparison; those optional extras never replace any individual image. Never reuse or resize one size's product or scene image for another.
11. Deliver three clearly separated layers: construction charts, four individual clean finished-product images, and four individual photographic scene mockups for every requested size. State each size's actual color count, bead count, design mode, preserved features, individual product paths, individual scene paths, and color-audit path. Mention optional contact sheets or comparisons only when explicitly requested and generated. Label scene images as synthetic presentation imagery.

## Required photographed effect presentation

Keep construction and presentation as separate layers:

- Required delivery has three layers, never two: (1) construction files, (2) clean finished-product images on an unobtrusive neutral studio card with no hand or craft-room scene, and (3) scene mockups showing the exact same products in a hand/workspace environment.

- Treat `pattern.png`, `grid.csv`, and `color-counts.csv` as the construction source of truth. They are intentionally mirrored from the input so physical ironing flips the final piece back to the input direction. Never infer construction cells or MARD counts from a generated photograph.
- Treat `presentation-pattern.png` as the only subject-rendering matrix. Its complete second mirror matches the input photograph's direction. The source photograph is a secondary identity/direction check only.
- Never give the bead subject to an image generator. Generate only an empty photographic hand/workspace plate when needed, then composite the subject with `scripts/render_exact_effects.py`. This is mandatory because prompt-only image generation cannot guarantee exact white hair/eye highlights or cell colors across four finishes.
- Render a real, recently finished flat fuse-bead charm photographed close-up on a phone: small visible round beads and holes, fine regular grid, lightly heat-fused joins, stepped edges, slight thickness, plastic highlights, tiny shadows, natural fingers, and an ordinary softly blurred craft setting. The deterministic subject layer, not the background generator, controls those bead properties.
- Keep the subject large and sharply focused. Keep the hand and background photographic rather than pixelated. Prefer a square single-image result unless the user requests another framing.
- Use a selective one-cell dark contour where it clarifies the outer silhouette or an internal overlap. Do not force a heavy black outline around every skin, hair, or clothing boundary.
- Add glitter, pearl, transparent, or translucent bead effects only when the user explicitly requests them or the planned bead inventory records such a finish. Never let decorative highlights create fake construction colors.
- Label the result a synthetic craft-photo mockup. It is a presentation aid, not proof that the item was physically built and not a substitute for the grid.
- Render and deliver four separate clean products from one identical cell matrix: `product-standard-hole.png`, `product-full-fuse.png`, `product-towel.png`, and `product-textured-mesh.png`. Never combine them into one primary deliverable.
- Render and deliver four separate photographic scenes from that same matrix: `scene-standard-hole.png`, `scene-full-fuse.png`, `scene-towel.png`, and `scene-textured-mesh.png`. The deterministic circular-bead engineering render is `bead-layout-preview.png`; never present it as either a product image or a scene image. A contact sheet is an optional extra only when explicitly requested.
- Enforce one occupied cell = one physical bead = one MARD color. Central holes and brightness-only highlights are allowed; half-colored walls, pie-slice splits, neighbour-color rims, and facial features painted inside another bead are automatic rejection failures.
- If multiple board sizes are requested, render four locked mockups from each validated mirrored pattern. Name or label them by board size; do not reuse or rescale the 52×52 mockups as the 78×78 results.

## Portrait command

Preferred anime-Q portrait after art direction:

```powershell
python scripts/make_bead_pattern.py --palette USER_MARD_221.csv APPROVED_TRANSPARENT_Q_MASTER OUTPUT_DIRECTORY `
  --subject-mode cutout --design-mode portrait-cartoon `
  --face-box X,Y,W,H `
  --focus-box X,Y,W,H --focus-weight 8 `
  --accent-color "#E31B23" --max-colors 16
```

Deterministic fallback when no art-direction prepass is available:

```powershell
python scripts/make_bead_pattern.py --palette USER_MARD_221.csv INPUT_IMAGE OUTPUT_DIRECTORY `
  --mask MASK_IMAGE --subject-mode cutout --design-mode portrait-q `
  --source-crop X,Y,W,H --face-box X,Y,W,H `
  --head-scale 1.50 --body-scale 0.96 --body-height-scale 0.82 `
  --focus-box X,Y,W,H --focus-weight 8 --max-colors 16
```

Explicit natural-proportion exception:

```powershell
python scripts/make_bead_pattern.py --palette USER_MARD_221.csv ART_DIRECTED_TRANSPARENT_MASTER OUTPUT_DIRECTORY `
  --subject-mode cutout --design-mode portrait-pose `
  --face-box X,Y,W,H `
  --focus-box X,Y,W,H --focus-weight 8 `
  --max-colors 16
```

The source crop, face box, and focus boxes use original source-image pixel coordinates. Repeat `--focus-box` for multiple objects. If automatic face detection is visibly correct, `--face-box` may be omitted.

For a non-portrait subject:

```powershell
python scripts/make_bead_pattern.py --palette USER_MARD_221.csv INPUT_IMAGE OUTPUT_DIRECTORY `
  --mask MASK_IMAGE --subject-mode cutout --design-mode semantic `
  --focus-box X,Y,W,H --max-colors 20
```

For a pre-art-directed transparent chibi master:

```powershell
python scripts/make_bead_pattern.py --palette USER_MARD_221.csv CARTOON_MASTER OUTPUT_DIRECTORY `
  --grid-size 52 --subject-mode cutout --design-mode portrait-cartoon `
  --portrait-view front `
  --face-box X,Y,W,H --focus-box X,Y,W,H --focus-weight 8 `
  --accent-color "#E31B23" --max-colors 16
```

## What the semantic design pass must do

- `portrait-pose` uses isotropic fitting and preserves head tilt, shoulder line, torso axis, limb placement, garment silhouette, and center of gravity.
- Anime-Q composition is the default for people: enlarge the head moderately without cropping away the original gesture, substantial upper body, or signature object.
- Shorten anatomy selectively while retaining shoulders, torso, limbs, clothing, and gesture. Reject both a thin miniature adult and a stepped toy-brick body.
- Focus regions are not merely color-weighted: their outer shape and body attachment must remain legible after compression.
- Weighted MARD selection gives facial features, significant edges, focus boxes, and accent colors more influence than low-detail fill.
- In `portrait-cartoon`, treat the approved art-direction master as authoritative. Preserve its facial pixels through semantic weighting and MARD mapping; never flatten the face or procedurally redraw its eyes, brows, nose, or mouth.
- Respect viewing direction. `front` protects and validates a paired-eye composition. `profile-left` and `profile-right` protect only the one anatomically visible eye and never synthesize a second. `back` disables face detection and all eye/brow/nose/mouth requirements; it validates a head/hair anchor, body mass, shoulder/torso pose, hair flow, clothing back, and signature objects instead.
- Preserve visible eye light as part of that authority. After mapping, detect each dark pupil as a connected component before placing any highlight bead. For 52×52, use exactly one H2/near-white bead per eye in the pupil's lower-left quadrant, with both beads on the same global row and the same global side; do not mirror them toward the nose and do not add a second white or transition bead. This prevents a white bar and cross-eyed appearance at the smaller scale. For 78×78, keep exactly four H2/near-white cells in a compact 2×2 block per eye. Anchor every motif to the actual pupil boundary and keep it separated from the sclera whenever geometry permits. Never place a light on skin, brow, hair, sclera, or outside the pupil; do not enlarge the eye, add a black frame, or shift its baseline. Use an eye-style reference only for this dark-pupil/highlight relationship, never for identity, hair, pose, clothing, or composition.
- In `portrait-q` fallback, explicitly reserve a clean light sclera color and a muted rose mouth color so large hair or clothing masses cannot crowd essential facial colors out of the limited palette.
- Spend explicitly requested extra colors on coherent hair, clothing, skin-edge, and signature-object planes. In `portrait-cartoon`, use up to six coherent skin-related colors and eighteen face-box colors at a 20-color ceiling. A requested 52×52/30-color version may use up to eight coherent skin colors and twenty-six face-box colors; a detailed 78×78/40-color version may use up to twelve coherent skin colors and thirty-four face-box colors because that box includes surrounding hair. Accept these higher limits only when the preview shows continuous intentional planes rather than isolated skin speckles. Never introduce dithering merely to consume the allowance.
- Island cleanup protects facial zones and important edges instead of erasing every one-cell component indiscriminately.
- `portrait-pose` redraws the facial core as compact bead-icon art: paired one- or two-cell-wide dark vertical eyes, balanced coral cheek cells, one optional tiny coral mouth, flat skin, and no mandatory brows, eye whites, irises, or nose. The result should resemble a deliberately designed fuse-bead doll face, not a reduced anime screenshot.
- Generate both eyes as one mirrored pair with one shared horizontal and vertical adjustment. Give them identical width, height, row occupancy, and baseline; never snap the two eyes independently to nearby occupied cells. Clear the same one-cell skin-colored buffer around each eye so hair or face shadows cannot make one eye appear wider, lower, or differently oriented.
- Only `portrait-q` fallback may draw one jointly placed pair of compact anime eyes, thin separated brows, one nose cue, and a restrained rose mouth. Search one shared translation for both eyes and never snap them independently.
- In `portrait-q` fallback, collapse recognized skin to one flat MARD color and hair inside the face box to at most two tones. Limit the face box to at most nine colors. Never apply this flatten-and-stamp routine to `portrait-cartoon`.
- Keep facial features separated by skin cells. Their colors must contrast with the surrounding skin mass at normal viewing size, not merely exist as metadata.
- Background and body gradients may be flattened aggressively. Important shapes may use stepped outlines, selective contrast, and asymmetric clusters like comic/pixel art.
- Use dark one-cell contours selectively along the outer silhouette and essential internal separations. Preserve stepped geometry, but avoid a uniform heavy outline that thickens limbs, closes facial gaps, or changes the pose.
- Keep dithering off by default. Global dithering usually turns hierarchy into noise at construction scale.
- Preserve opaque white subject regions as construction cells. Never infer transparency from RGB whiteness alone; remove only border-connected background or use a verified mask/alpha channel.

## Portrait rejection tests

Reject and revise a portrait if any condition fails:

- The person cannot be recognized as a face-bearing character at the size of `distance-preview.png`.
- In `portrait-pose`, either dark vertical eye disappears, the cheek blocks are unbalanced, or face details compete with the silhouette.
- The eyes occupy different rows, have unequal cell counts or shapes, are not mirrored around the facial centerline, or either eye touches a dark hair/shadow cell and visually changes width.
- For a profile, the visible eye is missing or unclear, a second frontal eye has been invented, or a dark hair/brow component has been mistaken for a second pupil. Paired-eye symmetry tests do not apply to a declared profile.
- For a back view, any face or eye has been invented, the crown/head-hair anchor is lost, or the rear shoulder line, hair flow, clothing back, and pose no longer match the source.
- In `portrait-q`, either eye lacks a readable high-contrast cluster, the pair is not aligned as one designed unit, or either eye merges into hair/eyebrows.
- In `portrait-cartoon`, palette mapping changes the approved eye shape, replaces it with a fixed black rectangle/ring, produces a mask/goggle impression, loses either pupil/highlight relationship, or makes the face less attractive than the art-direction master.
- Either eye lacks the exact scale-specific reference highlight (one lower-left white bead on 52×52, or an inner white 2×2 group on 78×78), the 52×52 highlights are mirrored toward the nose, occupy different rows, contain extra white/transition beads, or become a white bar, the 78×78 eyes receive unequal highlight counts or relative layouts, the group merges into the sclera, or a highlight lands outside its detected dark pupil component.
- The nose and mouth share a muddy color, the mouth is darker/browner than a muted rose, or unnecessary blush/noise appears on the cheeks.
- In scripted fallback modes, skin uses more than one MARD color, hair within the face box uses more than two tones, or the face box uses more than nine colors. In `portrait-cartoon`, reject random one-cell skin noise or more than six coherent skin-related colors, but do not destroy designed features merely to meet the fallback limit.
- Except for `back`, the facial core is narrower than 10 cells in `portrait-pose` or the view-appropriate anime-Q threshold. A pure back view has no face-width requirement.
- In `portrait-pose`, the head/body ratio, shoulder line, torso axis, hand location, stance, or garment silhouette differs materially from the source.
- In an anime-Q result, the head is not visibly emphasized, exceeds about 58% of occupied cells, or reads as a giant bobble head.
- Fewer than 40% of occupied cells or fewer than 180 cells remain for body, pose, clothing, hands, and accessories, or the body reads as a featureless stick/block.
- Hair mass, face silhouette, and skin region collapse into one undifferentiated blob.
- A protected signature region has fewer than twelve occupied cells, or the requested object is lost, merged into the body, detached, geometrically unrecognizable, or has the wrong dominant color.
- The torso remains naturally elongated, becomes a short stepped block, or the first normal-distance impression is either “small adult” or “head with token body” rather than “anime-Q character”.
- The enlarged head has an implausible neck/shoulder connection.
- The eyes are readable only in the enlarged detail image but disappear at normal viewing distance, or they become harsh black symbols that dominate the face.
- Low-priority texture competes with the eyes or signature object.
- A white/light torso or garment panel shows checkerboard, transparency, a background-colored channel, or a visibly implausible missing block. Natural negative space between arms, hair, and body is allowed; holes inside the garment silhouette are not.
- The portrait uses more than 16 colors without a user-requested reason, or an extended 30/40-color version spends its extra colors inside the face or as isolated noise.

Do not invent a different identity. Preserve hair length/color, face direction, clothing, pose, skin-family relationship, and signature-object geometry from the source.

## General validation

Require all of the following:

- Grid is exactly the requested 52×52 or 78×78 size.
- Unique non-empty MARD codes are 1–40 and do not exceed the requested limit; 21–40 colors require an explicit user request.
- Every non-empty cell uses a code present in the chosen palette.
- Per-color counts sum to the occupied-cell count and fit the requested board.
- White/light subject cells are opaque and have MARD codes; transparent empty cells have no codes and appear as gray checkerboard cells in the construction preview.
- In input/presentation direction, `portrait-cartoon` eye highlights use the exact scale-specific motif: on 52×52, one lower-left H2/near-white cell per visible eye; on 78×78, four inner H2/near-white cells in a 2×2 group per visible eye. Construction-space anchors are the exact horizontal mirror of those motifs. Every anchor lies inside its mirrored pupil box. Frontal pairs additionally share one normalized motif and global side without nose-side mirroring; a declared profile validates only its single visible eye.
- PNG, CSV, JSON, legend, and counts agree.
- No half-transparent construction cell exists; source files are never overwritten.
- Construction files and construction-space metadata are the complete horizontal mirror of the input photograph. `presentation-pattern.png` is byte-for-byte equivalent to a horizontal flip of `pattern.png`, returns to the input direction, and is used by every generated effect.
- `effect-color-audit.json.ok` is true, reports one presentation hash shared by all four product images and all four scene images, and confirms that every white hair/eye highlight coordinate is preserved in all eight outputs.
- Every generated effect photo preserves the validated silhouette, pose, view direction, applicable eye alignment, signature-object relationship, and exact cell-level MARD assignment. Every bead body has one solid MARD base color and every facial mark is made of whole cells; the photo is never used to validate bead counts or MARD codes.
- Every requested board size has its own deterministic `bead-layout-preview.png`, four separate clean product images, and four separate photographic scene images. Contact sheets and multi-size comparisons are optional and exist only when the user explicitly requests them.
- `summary.json` reports `ok: true`. Default photographed-person outputs use an approved anime-Q master with `portrait-cartoon` and must pass source-eye preservation, controlled-face-color, face-width, head/body-balance, and retained-pose checks. Fixed facial anchors, one-skin-plane, and at-most-nine-face-color checks apply only to scripted fallback modes. A human visual review of `distance-preview.png` remains mandatory because numerical checks cannot approve an ugly or frightening face. `portrait-q` is only the fallback; `portrait-pose` is only the explicit natural-proportion exception. Default portraits use at most 16 colors; explicitly requested extended versions respect their 30/40 ceiling.
- Output records palette provenance and the screen-HEX warning.

## Outputs

- `pattern.png`: exact requested-size RGBA construction pattern, already mirrored from the input photograph.
- `preview.png`: nearest-neighbor enlarged result.
- `presentation-pattern.png`: exact horizontal mirror of the construction pattern; it matches the input photograph's direction and is the orientation authority for finished-product imagery.
- `presentation-preview.png`: enlarged mirrored reference for effect generation.
- `preview-on-grid.png`: nearest-neighbor result over a gray checkerboard so opaque white beads remain visibly distinct from empty cells.
- `distance-preview.png`: normal-viewing-distance recognition check.
- `bead-layout-preview.png`: deterministic size-labelled circular-bead engineering render generated from the exact code grid; useful for structural checking, but not the finished-product effect image.
- `product-standard-hole.png`, `product-full-fuse.png`, `product-towel.png`, `product-textured-mesh.png`: four clean, unobstructed finished-product views on a neutral studio card.
- `product-preview.png` (optional, explicit request only): labelled 2×2 contact sheet of the four clean products; never a substitute for the four individual product files.
- `scene-standard-hole.png`, `scene-full-fuse.png`, `scene-towel.png`, `scene-textured-mesh.png`: four photographic hand/workspace scene mockups using the exact same products.
- `scene-preview.png` (optional, explicit request only): labelled 2×2 contact sheet of the four scene mockups; never a substitute for the four individual scene files.
- `effect-*.png`: backward-compatible aliases of `scene-*.png`; do not use these aliases as a substitute for the clean product set in new deliveries.
- `effect-color-audit.json`: presentation-pattern hash, exact white-cell coordinates, shared-cell-map assertion, direction assertions, and one-bead-one-base-color result.
- `face-detail.png`: enlarged final face crop for eye/brow/nose/mouth inspection.
- `fitted-subject.png`: designed grid-size source before MARD mapping.
- `semantic-design.png`: body (green), head (orange), face (red), and protected focus (blue) boxes over the designed source.
- `semantic-weight.png`: heat map of the information priority given to each cell.
- `grid.png`: numbered construction chart with MARD legend.
- `grid.csv`: row/column MARD codes.
- `color-counts.csv`: required beads and reserve.
- `pattern.json`: grid, boxes, design mode, and feature anchors.
- `summary.json`: validation, counts, face width, facial-region and skin-plane color counts, head/body scales and ratio, occupied-cell counts, protected-region counts, and anchors.
- `product-size-comparison.png` and `scene-size-comparison.png` (optional, explicit request only): separate labelled size comparisons for clean products and photographic scenes.

## Palette policy

Require the user-supplied CSV to contain exactly A1–A26, B1–B32, C1–C29, D1–D26, E1–E24, F1–F25, G1–G21, H1–H23, M1–M15 (221 codes). Match against its actual RGB values; never rename a 291-color result as 221. P/Q/R/T/Y/ZG are excluded. White/highlight beads must be opaque and near-white in the supplied table; empty cells remain transparent. No manufacturer RGB values are assumed or supplied by the code. Record the palette filename and version in project records without exposing personal directory paths.

Read `references/palette-provenance.md` and `docs/PALETTE_IMPORT.md` for sourcing, calibration, and import. Public availability of a palette does not establish redistribution permission. Keep the user's CSV outside the repository; never commit it, a photograph, or private output folders.

## Construction handoff

State that an adult should iron with dry heat, protective paper, ventilation, and a test swatch. Do not prescribe one guaranteed temperature because boards, irons, bead material, and batches vary.

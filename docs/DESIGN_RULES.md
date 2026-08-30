# Design rules

## Information hierarchy

1. Identity: eye pair, eyebrows, mouth, glasses, hairstyle, face silhouette.
2. Signature requests: bag, hat, instrument, bowl, garment pattern, gesture.
3. Outer silhouette and dominant light/dark masses.
4. Supporting body and clothing planes.
5. Texture, folds, background, and photographic noise.

Cells and colors must be spent in that order.

## Portrait composition

- A portrait is art-directed before it is quantized.
- Preserve identity, original pose, head tilt, shoulder line, arms, hands, hair length, clothes, and requested objects.
- Enlarge the head enough to support designed features without turning the body into a stick or token block.
- For half-body anime-Q work, keep substantial body information and normally reserve 42%–55% of occupied cells for non-head content.

## Face construction

- Build eyes as a paired system with one shared baseline and lighting direction.
- Preserve sclera, iris/pupil contrast, separated brows, a tiny nose cue, and a restrained mouth.
- Keep skin in coherent planes; avoid isolated one-cell speckles.
- 52×52: one white catchlight per eye, same global lower-left pupil side and same row.
- 78×78: one compact white 2×2 catchlight group inside each pupil.
- Do not mirror catchlights toward the nose. Do not allow high-light cells to land on hair, brow, skin, or sclera.

## White versus transparent

Transparency is determined by alpha or a verified mask, never by RGB whiteness. White clothes, shoe panels, eye whites, and highlights must use real MARD light/white codes. Empty cells remain transparent and are shown as a checkerboard in construction previews.

## Rejection conditions

Reject a result when:

- the subject no longer reads at normal distance;
- the eyes differ in baseline, shape, count, or lighting direction;
- the face looks muddy, frightening, cross-eyed, moustached, or noisy;
- head/body balance becomes either a miniature adult or a bobble head with a token body;
- a protected object loses shape or attachment;
- white garments contain background holes;
- color allowance is consumed by random texture rather than useful planes;
- the grid, counts, palette, PNG, CSV, and JSON disagree.


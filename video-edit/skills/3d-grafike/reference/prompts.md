# Reference pictures

The picture is made in the spirit of the BRAND, with ElevenLabs or fal (whichever is connected), and the 3D model is built from it by hand in
Blender. One sheet per character is enough; it needs clear shapes, not effects. Fill every [bracket] from the brand and `look.json`; an empty
bracket is a question for the user, not a place for the usual answer.

**Material**, for [material] below:

| surface | words |
|---|---|
| felt | wool felt clothes with visible fibres, matte clay face and hands |
| clay | hand-shaped modelling clay, soft fingerprints, matte |
| vinyl | smooth glossy designer toy, clean moulded forms |
| paper | thick matte paper and cardboard forms, clean edges |
| wood | hand-painted turned wood, fine grain, satin varnish |
| watercolor | sculpted figure painted with watercolour, soft pools of pigment, darker at the edges, paper grain |

**Character sheet** (16:9, the best image model the user has: Nano Banana Pro / GPT Image / similar)
> Character reference sheet of a small handmade figure: [who: age, build, hair, clothes, one prop that belongs to this brand].
> [material]. Mood: [words]. Colours: [3-5 brand hex colours, and what each one is on]. Four views in a row on a plain light grey background: front,
> three-quarter, side, back. Same figure, same size, standing, arms slightly away from the body, simple face. Soft studio light, no text, no logo.
> Avoid: [never].

**Animal / prop / product sheet**: same text, "small handmade [animal or thing]", views: side, three-quarter, front, top.

**World** (hills, tree, street, shop): "handmade miniature set of [what], [material], [colours], side view, plain grey background".

**The brand already has a mascot, drawing or product photo**: give that picture as input and ask for "the same character as a small 3D figure,
[material], keep the colours, proportions and clothes". Never redraw a logo or a label: take it from the brand's own file.

## Watercolour first, then 3D
A nice way to choose the character, for any brand; also the ready style when there is no brand:
1. Picture: "Watercolour painting of [who / what], soft washes with pools of pigment, paper grain, no black outlines, no text, whole figure, plain
   white paper. Colours: [brand colours, or: muted earth and blue-grey with one warm accent]". It is quick and cheap to change, so settle who it is here.
2. The user says yes to the painting.
3. The sheet: give the painting as input, "the same character as a small 3D figure, [material], four views ...". Any material works. With `watercolor`
   the painted colour stays on the 3D figure; with `felt` or `clay` only the character and the colours carry over.

## Rules
- Tell the user the price first; ask before you spend more than a few sheets. Never pay twice for the same request:
  look for a finished picture before you run it again.
- ElevenLabs: image generation in the creative tools; fal: ask `recommend_model` with the sentence above.
- Neither is connected: say that one of them makes the character more their own, offer to help connect it, and go on from `look.json` and words if they don't want to.
- Paid image-to-3D services are not needed: they give a frozen statue with one baked texture that cannot walk.
- Take from the sheet: height in heads (count them), width of shoulders : head, hair shape, 4-6 colours (read the hex from
  the lit side, then use it a bit darker), two or three details.
- Do not ask for a real person, another firm's character or "in the style of" a living artist.

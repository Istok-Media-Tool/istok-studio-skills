# What goes wrong and what fixes it

**"I don't see that it is 3D"** - the body stands frontal, flat even light, plain colours. Turn it 25-40 degrees, move the key light
more to the side (`key=(-4,-3,5)`), lower `amb_e`, let it turn once in the scene, add a brim / bag / book that throws a shadow.
**Looks pasted on** - sharper than the shot (raise `grade.blur`: .5 for a sharp phone shot, 1-1.5 for a soft background), too
saturated, black level too low, or light from the wrong side. Compare with a real object at the same depth.
**Floats** - `pitch` is wrong. It is the angle at which the camera sees the surface: desk at chest height 9-14, camera above the desk 17-28,
floor in a level shot 12-16, floor in a wide shot from above 25-40, shelf at eye level 3-6. The camera walks or looks down on a room: do not guess, solve it with `Room`
(library.md). Too small = feet look like they stand on a line, too big = seen from above.
Or the feet pixel is not on the surface: look at the contact shadow.
**Hard edge in a shadow** - `st.ground()` strip ends inside the shadow: make it larger, and limit it with `shadow_on`. With a moving camera draw `shadow_on` well past the frame edge.
**Shadow falls on the wall / on the person** - `shadow_on` polygon of the table top; `"front_noshadow"` layer for something in the air.
**A gap between a tree and the table, or hills cut in front of it** - the edge was guessed. Measure it on the CLEAN shot with `grid.py`, at 4 points, and again after every punch-in when there is
no track. The far edge is rarely level.
**Something is in the air for a few frames when a landscape rises** - the ground comes first. Everything that stands, drives or hides behind it (planet, car, rocket) starts 6-10 frames later or rises
together with it.
**Smoke, clouds and foam look like a hedgehog** - no `fuzz()` on them. Smooth lumps (`lump(ball(..),.26,2.2)`), rough `clay`, and at the end they get smaller over 8-10 frames, never gone in one frame.
**A long skirt on somebody who sits flashes in single frames** - a skirt is made for standing and walking. Seated people get trousers (`robe=0`).
**Holes in a graphic that lies on clothes, different in every frame** - the skin mask also took the shirt (brown, beige, orange). Hands must contain sure skin (a strong red part), everything else is
clothes; and read the video with BT.709 colours, OpenCV's own reader shifts them.
**Leaves by shrinking** - a tree or a house goes back DOWN behind the edge at full size, or rolls out. Shrinking looks like a computer effect.
**A prop changes from the back or belt to the hand in one frame** - the hand reaches it first (0.2 s), then the prop follows the hand (0.3 s).
**Climbs onto the table** - the shadow plane must end at the real front edge of the table, else it hides the legs that still hang below it.
**An animal looks angry or evil** - the half-closed lid slopes down to the nose. Turn the lid the other way, keep the eyes open while it faces us, blink in profile.
**A closed eye looks missing** - the lid needs a dark lash line (`lib/fox.py`, `lib/cat.py` have it).
**The head is hidden under a tree crown or a hat brim** - put the figure in FRONT of the tree (`dy=2.4` on the tree), tip the head up 8-12 degrees.
**Nobody sees that it is a phone (book, card)** - from the side it is only a line. Turn its face half to the owner, half to the camera.
**Dust, steam, breath look like pebbles or droppings** - never solid balls. Draw them in the compositing step as soft see-through blobs (5 overlapping Gaussian spots, 30 % at most) that grow, rise and thin out in 0.6 s.
**An animal's hind paw goes through its belly** - the hind leg bends knee FORWARD, shin BACK, paw flat. Look at the gathered pose in a still, from the side, at 200 %: a pale stub under a belly is read the wrong way.
**A phone, wallet or tool appears in the hand** - it comes from the pocket: the hand hangs at the hip, the thing grows to full size there in 4 frames, then the hand lifts it, in front of the body. The same way back.
**The first frame after a cut is empty** - when the shot cuts INTO a scene, the character is already there on that very frame.
**Behind a real glass** - put the glass into the matte in grey: about .4 inside, .9 on the rim and on dark lines, so the figure is seen through it.
**The preview shows a part that should be hidden** - it is only a quick sketch: big flat parts may show through each other and nothing hides below the table. Judge that in `--test`.
**Too much happens** - more than one action per 1.5 seconds is not calm any more. Take two actions out, or a longer part of the video.
**A tool seems to grow out of the cap or the back** - it starts behind the body. Let it swing out to the SIDE first, then up.
**A hand, leg or prop pops** - `render.py --check` looks at EVERY frame and prints `NOTE '...' leaps`. A real pop: two poses follow each other without a transition. Blend them over
6-10 frames, let a hand travel first and grab then, give the elbow the same transition as the hand.
**The hills or tree show their cut bottom** - `surface_edge`: they must go down behind the far edge of the table (place them 60-100 px below it).
`surface_edge` is one endless line: a figure that comes AROUND the corner of a table needs the table top painted into the matte (white) in every frame.
**Character in front of the person's hand / behind the person** - `front` is over everything, `back` is behind the person. If a hand passes in
front of a front character, move the character or give that moment to `back`. `matte.py` can take a plant, a chair or a bit of wall for the person: look at `check.jpg` at 200 % where the figure passes.
**Feet slide** - do not move `px` by hand while the legs walk: only `Walk` moves a walking puppet. Speed 0.75-1.15 (1.25 only for children or somebody in a hurry).
**Legs cross or knees bend backwards** - foot target too far (more than L1+L2 from the hip) or `y` sign: forward is -Y.
**A part vanishes, jumps or sits at the wrong place** - never read `matrix_local` back in the same frame after you set it, Blender gives the old
value. Keep the matrix in a variable: `M = T(..) @ R(..); a.matrix_local = M; b.matrix_local = M @ T(..)`.
**Hand is not where the prop is** - use `fist()` on the prop (library.md). Otherwise read `faR/faL.matrix_local` AFTER `P.pose()` and `bpy.context.view_layer.update()`.
Hands reach at most UA+FA from the shoulder (~2.1 units).
**Pops at the start** - scene starts too late or the entry point is not outside the frame (allow half of the figure's height).
**Too big / too small** - `scale` is frame pixels per puppet unit (adult ~7 units, child ~5, bird ~2).
**Slow** - `--spp 14` for tests, `--scale .5` for the first motion check, fur density `fuzz(..)` down for things under 100 px.
On a computer without a GPU: `--spp 12` and scenes under 5 s.
**"The graphics card ran out of memory"** - only one Blender may render at a time. `render.py` queues its own jobs and tries again by itself; close other
programs that use the graphics card (another Blender, Resolve, a game). Still no: `--chunk 15`, less `fuzz`, or `--scale .7`.
**Changed the scene, old pictures come back** - finished frames are kept. `--force` renders all again, `--force --frames 80-120` only a part.
**Flicker in soft shadows** - raise `samples` to 48 for that scene.
**Punch-in zoom or jump cut in the middle, same room** - keep ONE scene: one `track.json` over the cut (`track.py ... --ref 0`), all positions in the pixels of the
reference frame. The track carries the zoom, Blender renders at the new size, so the figure keeps its spot, its stride and its sharpness. Test both frames
at the cut; `qa.py` puts them side by side in `*_cuts.jpg`. Another place or angle = a new scene; to go on with the same motion start its clock where the
first one ended (`t = k / FPS + 5.48`).
**The figure must pass behind a thing (a phone on a stand, a lamp)** - `in_front` is one still mask that follows the camera. A thing that moves by itself: make a mask per
frame (white = the thing, `00000.png`...) and give the folder as `matte`, the figure in `back`.
**A character puts an arm around the person** - the whole figure goes in `back`; in `front` only the HAND, lying on the shoulder line (fingertips not lower than the
edge of the jacket's shoulder). Elbow BACK (`elbL=(-.25, 1, -.05)`), never out to the side or up: it would cross the face. Look at 4 frames of the hug at full size.
**A light rim around a real thing that hides the figure (phone, lamp)** - its mask is too wide and carries a strip of the bright wall. Shrink the mask, or take wall-coloured
pixels at its edge out of it.
**A prop gets longer in the wrong place (a cane's handle through the sleeve)** - scale only the straight part to length; the handle is its own object without scale.
**The video has rotation or a vertical format** - 1080x1920 works: `Stage(size=(1080, 1920))`; positions are in that frame.

## A light rim around the speaker's hands, hair or jacket
The old wall is still in the soft edge of the matte; it shows as soon as a dark or coloured figure stands behind. Look for it at 200 %
on moving hands, not only on the face. In scene.json: `"clean_edge": true`; if the rim stays, add `"matte_shrink": 1` (2 eats fingertips).
Leave both off when the edge is already clean: `clean_edge` can smear a sharp sleeve a little.
A thing on the shelf (vase, pot) that sticks to a hand: black it out in the matte PNGs of just those frames.
A phone on a tripod moves by a few pixels: its mask has to move with it, frame by frame.

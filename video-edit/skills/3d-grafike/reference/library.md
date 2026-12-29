# The library (what `from objs import *`, `from motion import *` and `from more import *` give you)

`reference/library.jpg` shows everything below. Units: 1 = one puppet unit, `scale` in `st.place` = frame pixels per unit.
Axes of every object: **forward = -Y, up = +Z, its own left = +X, ground = z 0**. Angles in degrees.

## A scene file
```python
from objs import *
from motion import *
FPS = 25
N = 150                                   # must be a plain number on this line
def build():
    st = Stage(pitch=12, key=(-3,-4,6), e=2.4, amb_e=.5, samples=28)
    st.ground(900, 1920, 830, 1060)       # x0, x1, far row, near row of the real surface (catches shadows)
    P = Puppet(POSTMAN, "postman")
    def frame(k):
        P.pose(stand(P.d, k / FPS)); st.place(P.root, 1500, 905, 62, yaw=-20)
        return {"front": [P.root]}        # layers: back, back_noshadow, front, front_noshadow
    return st, frame
```
- `Stage(pitch, key, e, soft, col, amb, amb_e, fill, rim, samples, size)`: `pitch` = angle the camera looks down on the surface; `key` = where
  the main light is, seen from the figure (x- = from the left, y- = from the camera, z = up; y+ = back light, shadow falls towards us);
  `e` its strength, `soft` its size (.1 sharp shadow, .6 very soft), `amb`/`amb_e` colour and strength of the room light.
- `st.place(root, px, py, scale, yaw=0, ground=None, roll=0, dy=0)`: the ground point of `root` stands on pixel (px, py) of the reference
  frame. yaw 0 = looks at the camera, -90 = to the left, +90 = to the right, 180 = back. `ground=row` = the row on which it stands in depth
  when `py` is lifted (jump, flight, growing). `dy` + farther / - nearer without moving on the picture (who covers whom).
- Visible in a frame = what is in the returned lists. Children of a listed root come along. `obj["hide"] = True` hides one part.

## The look of a brand: `look("look.json")`
At the top of `scene.py`, after the imports. Without it: felt and the library's own colours.
```json
{"name": "the brand", "surface": "vinyl",
 "colors": {"#566A8C": "#FF4A2E", "#4F8A88": "#1F3BFF"},
 "words": "bright, bold, city, a bit cheeky", "never": "pastel, fur, retro"}
```
- `surface` for everything soft in the scene (metal, glass and light stay what they are): `felt` (wool fibres) `clay` `vinyl` (glossy toy) `paper`
  `wood` (painted, grain on clothes and props) `watercolor` (pools of pigment). See `reference/surfaces.jpg`.
- `colors`: library colour -> brand colour. `render.py ... --check` prints every colour of the scene and says which entries match nothing.
  It is an exact match, so natural things (skin, leaves, a fox) stay as they are until you name them. Costumes take brand colours directly: `dict(BOY, top="#FF4A2E")`.
- `words` and `never` are for the pictures (`reference/prompts.md`) and for you. One thing in another material: `mat(col, "wood")` follows the look, `metal gloss glass glow` do not.
- One file per brand, kept with the brand's materials: the next video then looks like the same firm.

## Characters: `Puppet(costume, name)`
Ready costumes: `POSTMAN CHEF WITNESS JUDGE ASTRO VIEWER BOY GIRL WOMAN CELEB FAN PAPERBOY AGENT`. Change one: `Puppet(dict(BOY, top="#7E9A74", hat=None))`.
Keys: `skin hair hairstyle(short|bald|bun|long|curly) mustache glasses top leg shoe arm glove cuff topkw=dict(stripe=("#B5553B", .42))
belly(0-.4) robe(skirt length below the hip) flare shorts bareleg(all|shin) bare(sleeveless) hat helmet nose brow smile extra dims`.
`hat` = `cap(col, badge) basecap(col) fedora(col) widehat(col) chefhat bow(col)`; `extra` = function(puppet) that adds clothes: `suit_extra(tie)
vest_extra(col) collar(col)` or your own (attach to `s.body` or `s.head`). `dims`: `AD` adult, `WD` slimmer adult, `KD` child, or
`dict(AD, HR=.7, SW=.8)`: L1 L2 thigh, shin; T torso; UA FA upper arm, forearm; HR head radius; SW half shoulders; HW half hips; D depth; LW AW leg, arm radius.
Adult = L1+L2+SOLE+T+NK+2*HR, about 7 units; child about 5.

`P.pose(dict)`, everything optional:
- `hip=(y, z)` hip centre, default standing height; lower z = knees bend. `lean` forward, `sway` to its left, `twist`.
- `ftR ftL = (x, y, z, pitch)` ankle target, z = `d["SOLE"]` on the ground. `kneeR/L` = direction of the knee.
- `hR hL = ("swing", deg)` hanging arm, or `(x, y, z)` hand target from the ground point. `hand(d, side, x, y, z)` gives it in body
  proportions: side -1 = its right hand (image left when it faces us), x 1 = shoulder, y 1 = arm's length forward, z 0 hip, 1 shoulder, 1.4 over the head.
  `elbR/L` direction of the elbow, `palmR/L` where the palm looks, `hrotR/L` turn of the hand.
- `head=(nod, turn, tilt)`. Sit: `hip=(0, seat height)`, feet forward `y=-1.3`.
Parts for attaching: `P.body P.head P.handR P.handL P.faR P.faL` (forearms). A prop in the hand: see `examples/walk_and_react.py`.

## Motion
`Walk(P.d, scale, (x0,y0), (x1,y1), t0, speed=1, turn=24, carry=("R",))` -> `.t1` arrival, `.pose(t)` -> x, y, yaw, pose. Seconds of a walk at scale 62 (other scale: multiply by 62/scale):

| | speed | 200 px | 400 px | 600 px |
|---|---|---|---|---|
| adult | 1 / 1.25 | 2.1 / 1.7 | 3.7 / 3.0 | 5.3 / 4.3 |
| child | 1 / 1.25 | 2.5 / 2.1 | 4.5 / 3.7 | 6.5 / 5.3 |

So
for an action on a word use `Walk.arriving(d, scale, p0, p1, T_WORD - .6)`: it ends at that time and tells you when the scene must start earlier.
Entry point: about one shoulder width outside the frame (scale 62: x = 2010 for a 1920 frame). `carry` = that arm does not swing
(you set `hR`). `stand(d, t, seed, **pose)`, `turn_step(d, t, t0, dur, Q)` steps while turning, `blend(A, B, u)`, `mix(a, b, u)`,
`ramp(t, a, b)` 0->1, `pulse(t, a, b, soft)` 0->1->0, `spring(t, t0, dur, bounce)` grows with a small overshoot, `ss(x)` smooth 0..1.

## On the floor of a real room, also in depth: `from room import *`
`ROOM = Room(quad, long_m, height)` solves the lens from the four corners of one real rectangle in the shot (desk top: far-left, far-right, near-right, near-left; long_m = its
far edge in metres, a guess of 10 % is fine). Then you think in metres: `ROOM.px(X, Y)`, `ROOM.floor(x, y)`, `Stage(pitch=ROOM.pitch(X, Y))`,
`ROOM.stand(st, P.root, X, Y, unit, yaw)` (right size there, right lean of a wide lens), `w = ROOM.walk(P.d, A, B, t0, unit, pitch)` -> `.pose(t, end=yaw)`: he
walks towards or away from the camera, gets bigger or smaller, and his feet stay on their real spots. unit = metres of height / 7.1 (helper of 1.2 m: .17).
Compare two known things with the picture first (`ROOM.px(X, Y, h)`: a chair leg, a stool). `examples/room_floor.py`.

## Animals and props
| call | what | drive it with |
|---|---|---|
| `Bird(body, belly, beak, wing=, mask=, breast=)` | 2 units | `.pose(pitch, roll, flap in degrees: 55*sin(TAU*7.5*t), fold 0..1, tuck, beak 0..1, squash, head)` |
| `Hare()` 3 long, `Snail()` 2.5 long | run / crawl | `.pose(phase, height)`, `.pose(t)` |
| `Clock()` alarm clock, 4 high | time, ringing | `.set(minutes, ring 0..1, t)` |
| `book(col)` -> root, set | open book | `set(open 0..1, page 0..1)` |
| `phone() oldphone() gavel() stack(n) guitar() fiddle() bow_() stool() wand() popcorn() bulb() pot() bike() seatback()` | hand and stage props | some return (root, part, ...) |
| `leaftree(h, seed, fruit)` -> root, crowns; `avocado(s)`; `hills(w, h, seed, green)`; `sun()` -> root, rays; `planet() rocket() rover() star()` | worlds | `st.place` |

**Origin.** Puppets, hare, snail, clock, stool, pot, bike, rocket, rover, tree, stack stand on their origin. Everything else (bird, phone, book, guitar, fiddle,
bulb, popcorn, wand, avocado, star, sun, planet) has it in the middle, good for flying and for hands. To put one down: `g = grounded(b)` once in `build()`,
then place and list `g` instead (`b.pose(...)` still works). Hills, sun and planet are meant to rise from behind a table edge.

## `from more import *`: hands that hold, gardening
- `fist(mat(skin, "clay"))` closed hand around a bar along Y. **The way to hold anything with a handle:** `attach(fist(...), prop)` at the grip,
  `P.handR["hide"] = True`, move the PROP, and aim the wrist at it: `hR = grip + (0, 0, .13)`. The hand can then never slip off.
- `watering_can(col)` -> root (origin = grip, spout forward), tip; `trolley()` -> root, wheels, push bar at `BAR`; `Plant()` sunflower, `.set(u 0..1, t, sway)`, `.base`
  goes on the soil; `leaf(L, m, m2)`; `overalls` costume extra. `examples/hold_push_grow.py` uses them all.
- `clapperboard()` -> root, stick, set(open degrees), GRIP, TIP; `beret(col)` hat, `scarf_extra(col)` extra, `DIRECTOR` a whole film-director costume
- **A prop that must be there when the character needs it** arrives WITH the character (carried, pushed, pulled on a cart, rolled) or is there from behind the table
  edge. It never appears by itself.

## `from cat import *`: a cat, and how to make any four-legged animal
`c = Cat(); c.pose(spine 4 points, paws, mt, head, tail, ...)`, about 7 units sitting. `examples/new_animal.py` is the whole act: jump, sit, look, wave, leap.
`pose` in short: paws `{fR fL hR hL: (x, y, z, pitch)}` = ankles in body axes, z .25 on the ground, pitch + = toes down; mt `{R L}` = angle of the hind foot, 65-75 standing, 5 sitting;
spine points may also have an x (the body bends into a turn).
A dog, wolf, bear, cow or horse = copy `lib/cat.py` (or `lib/fox.py`, long muzzle and brush tail) next to your scene, change lengths, radii, colours in `paint` and rebuild `_head` (ears and muzzle make
the species). `from soft import *` alone gives:
- `painted()` + `paint(obj, fn)` any pattern on felt (stripes, spots, socks, a white belly); paint the wool returned by `fuzz` with the same `fn`
- `Bend(obj, L, wool).set(points)` a form that bends along a curve every frame: body, tail, neck, snake, elephant trunk, rope; `bez(4 points)` makes the curve
- `sm(a, b, x)` soft step between a and b, for edges of patterns

## `from fox import *` and `from gait import Gait`: a fox, and WALKING on four legs
`F = Fox()`, 6.6 high, 9 long with the tail, same `pose` as the cat plus `perk` (ears up). `examples/animal_walks.py` is the whole act: walks in, stops, looks up, lifts a paw, turns past us, leaves.
`g = Gait(speed(t), yaw(t), HOME, [(t0, t1), ...], T, C)` keeps four feet planted under a body on ANY path: stops, starts, closing steps, turns on the spot. `g.at(t)` -> x, y, yaw, phase;
`g.foot(name, t)` -> x, y in body axes, lift. `HOME` = places of the four paws; shift left and right by .4 so all four legs show from the side.
`trot` (below) is only for one straight exit; for walk in, stop, turn, walk out use `Gait`.

## `from climb import *`: ladder, climbing, hammer, thumb up, 3D LETTERS
- `text3d('3 SAVETA', mat, width=5.7)` solid letters, a real mesh, any language (`font=` a path to a .ttf). The camera must see them from the front: a sign is turned at most 25 degrees
- `Ladder(n, gap, hw)`, `climber(ladder, matrix, y0, sole, x, up, hw)` -> feet, hands and hip height of climbing `up` rungs; ladder wider than the shoulders, knees outwards (`kneeR/L`)
- `Relay(rest).add(t0, t1, target, arc)` = one hand through many jobs, never a jump between them; `aim`, `mixm` = a tool from the belt to the hand to the nail; `thumb()` fist with the thumb up
- Whole act: `examples/climb_and_nail.py`. Its `audit()` prints limbs that pass through the ladder or cannot reach: copy it when a body touches a complicated thing
- **Several things that touch** (ladder, board, person): one `W = empty('world')`, everything a child of it, only W goes through `st.place`, the rest is in units (`Walk(d, 1, ...)`, `P.root.matrix_local = T(X, Y, 0) @ R(0, 0, yaw)`)
- Layers do not throw shadows on each other: things that stand close together belong into the SAME layer. A board behind the table edge + a figure on the table = one `back` layer with a matte and no `surface_edge`; `st.ground` hides what is below the table
- `st.ground(x0, x1, (left row, right row), y1)` = a far edge that is not level. `mat(col, 'wood', across='Z')` = grain along a horizontal plank

## `from van import *`: a delivery van, a parcel, and DRIVING
`V = Van(); V.set(roll, steer, doors=(right, left), bounce, pitch, lean, squash, hop)` 7.5 long, 6 high; `G = Gift(); G.set(squash, wob)` parcel with a bow. Whole act: `examples/drive_and_deliver.py`.
- `Drive(...)` = the rear axle follows the curve, every wheel turns by the way it rolled, `height(X, Y)` = a hidden ramp behind the table edge. Good for any car, bus, tractor, cart
- `Room3` (lib/room.py): `put` places a rigid thing in metres in any pose, also tilted, in the air or below the surface; `table(st, quad)` = shadow plane with the four real corners of a table seen at an angle
- `side(outline, w, m)` a body from its side view, `rnd(points, r)` round corners, `cut(body, box)` hollow it out (then line the inside with thin boxes and box in the wheels)

## `from pig import *`: a piggy bank, coins, and everything round on four legs
`P = Pig(); P.pose(z, squash, pitch, roll, feet, head, ear, tail, happy, sway)`, 3.9 high, 5 long; `HIP` = home places of its feet; `coin()` gold coin; `SLOT` where it
falls in. Whole act: `examples/hop_and_trot.py` (hops in, three coins with three different reactions, turns, trots out). Motion, all in `motion.py`:
- `hops(t, H, x, yaw)` jumps from a list; squash BEFORE the take-off and AFTER the landing with `kick(t, moment, up, down)`; `ring(t, moment, f, d)` for what trembles after it
- `trot(d, off, S)` one leg of a four-legged walk, feet planted; diagonal legs share `off`. Convert it to the body axes as in the example (`gx, gy`)
- `bone(obj, a, b, L)` a leg that also stretches between two points
- Three times the same thing (coins, knocks, drops) = three DIFFERENT reactions.

## Building something new (all return a Blender object)
`mesh(name, vertices, faces, m)` your own shape;
`ball(r or (rx,ry,rz), m, loc, rot)`, `box((x,y,z), m, loc, rot, bev)`, `capsule(L, r0, r1, m)`, `tube(points, r or [r...], m)` (wire, handle, stalk, string),
`loft([(z, rx, ry[, cx, cy])...], m)` (anything turned or round-ish: bottle, bell, body, hat), `plate([(x,z)...], thickness, m)` (cut-out: star, leaf, sign),
`sculpt([shapes], m, voxel, smooth)` melts shapes into one clay form (heads, animals, hands), `join([..])`, `torus(R, r, m, M)`.
Rotations in `ball/box` are radians, in `R(x,y,z)` degrees. Place with `attach(obj, parent, T(x,y,z) @ R(rx,ry,rz))`; `empty("name")` is a joint or a root.
Handmade look: `lump(o, .03, 2, seed)` uneven surface, `fuzz(o, density 900, length .04)` wool (skip it on things under 60 px).
Materials `mat("#hex", kind)`: `felt cloth clay wood paper metal gloss glass glow(e=2)`; `stripe=("#hex", period)`.
Build order that works: big form with `loft` or `sculpt` -> `lump` -> second colour -> details 3-6 % of the size -> `fuzz` last.
An opening in wool (slot, mouth, pocket): move the hairs whose root lies there inside the body (4 points per hair) and lay the dark strip along the surface, not as one flat
polygon; see `Pig`. Names with an underscore are not exported by `import *`: `from p3d import _getco, _setco`.
Moving parts get their own `empty` at the hinge; set `matrix_local` in `frame(k)`.

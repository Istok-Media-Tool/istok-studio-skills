"""EXAMPLE 4 - hands that really hold things: a gardener pushes a cart in, waters the pot, the flower shoots up on the word, he pulls it out.
Shows: a prop that arrives with the character, fist() on a handle, one matrix used for several parts, water drops, growing."""
import math
from objs import *
from motion import *
from more import *
FPS = 25
N = 200                       # video frames 88..287
SCALE = 60
FEET = (105, 968)
GAP = 3.2                     # units between the gardener and the pot
ROW = 9                       # trolley stands this many px nearer
T_IN, T_WORD, T_OUT = 2.9, 4.08, 5.1
CX = GAP * SCALE
SOIL = 1.75                             # soil height


def build():
    st = Stage(pitch=12, key=(-3.4, -4, 5.2), e=2.3, soft=.45, amb_e=.5, samples=28)
    st.ground(-700, 1300, 849, 1079)
    WHO = dict(skin="#DDA682", nose="#CF8A6C", hair="#D8D2C6", mustache=1, top="#B4623F", cuff="#C47A55", leg="#56708C", shoe="#5E6B3C", hat=widehat("#D8B974", "#7C4A2E"), extra=overalls, dims=dict(AD, HR=.68))
    P = Puppet(WHO, "gardener"); d = P.d; skin = mat(WHO["skin"], "clay")
    can, TIP = watering_can(); attach(can, P.root); attach(fist(skin), can); P.handR["hide"] = True
    tr, wheels = trolley(); fl = attach(fist(skin, .2), tr, T(*BAR))
    tc = mat("#B8663F", "clay", sss=0., rough=.75, bump=1.6); pt = attach(empty("potj"), tr, T(0, 0, .6))
    attach(lump(loft([(0, .56, .56), (.04, .6, .6), (.85, .78, .78), (.9, .8, .8)], tc, "pot", 56, 5), .02, 2), pt); attach(lump(loft([(.86, .86, .86), (.9, .9, .9), (1.2, .92, .92), (1.24, .9, .9), (1.24, .78, .78), (1.1, .77, .77)], tc, "rim", 56, 4, cap=False), .02, 2), pt)
    so = lump(loft([(1.02, .78, .78), (1.12, .78, .78), (1.2, .4, .4), (1.22, .02, .02)], mat("#3E2A1E", "felt", bump=4.), "soil", 48, 4), .08, 5); attach(so, pt)
    pl = Plant(pt); pl.base.matrix_local = T(0, 0, 1.12)
    wm = mat("#CDE9F7", "gloss", rough=.05, var=.02); WR = empty("water"); rng = np.random.default_rng(3); D = []
    for j in range(7):
        for i in range(12):
            D.append((attach(ball((.038, .038, .14), wm, seg=14), WR), j, i / 12 + rng.uniform(0, .07), rng.uniform(.8, 1.15)))
    SP = [(attach(ball(.05, wm, seg=12), WR), rng.uniform(0, 1), rng.uniform(-2.8, -.3), rng.uniform(.3, .6)) for _ in range(9)]
    p0 = (-68 - CX, FEET[1])
    wi = Walk.arriving(d, SCALE, p0, FEET, T_IN, speed=1.25, carry=("R", "L")); wo = Walk(d, SCALE, FEET, (-80 - CX, FEET[1]), T_OUT, speed=1.3, carry=("R", "L"))
    print("WALKS", wi.t0, wi.t1, wo.t0, wo.t1, flush=True)

    def frame(k):
        t = k / FPS; POUR = 76; BACK = 12
        if t < wi.t1: x, y, yaw, Q = wi.pose(t); yaw = mix(yaw, POUR, ramp(t, wi.t1 - .3, wi.t1))
        elif t < T_OUT:
            x, y = FEET; yaw = mix(POUR, BACK, ramp(t, T_WORD + .32, T_WORD + .8)); Q = turn_step(d, t, T_WORD + .32, .5, stand(d, t))
        else:
            x, y, _, Q = wo.pose(t); yaw = mix(BACK, wo.yaw, ramp(t, T_OUT - .02, T_OUT + .4))
        cx = x + CX - 85 * max(0, (t - 7.3) / .66) ** 1.6;      # the gardener is already outside: the trolley keeps its speed
        st.place(tr, cx, y + ROW, SCALE); st.place(WR, cx, y + ROW, SCALE); st.place(P.root, x, y, SCALE, yaw)
        for e, wx, wy in wheels: e.matrix_local = T(wx, wy, .27) @ R(0, math.degrees((cx - 297) / SCALE / .27), 0)
        bpy.context.view_layer.update(); W2P = P.root.matrix_world.inverted() @ tr.matrix_world; P2W = W2P.inverted()
        A, B, F0 = T_IN + .62, T_WORD - .05, .42
        # right hand: the can
        base = d["L1"] + d["L2"] + d["SOLE"]; canup = lambda t: ramp(t, T_IN - .15, T_IN + .5) * (1 - ramp(t, T_WORD - .04, T_WORD + .34)); cant = lambda t: ramp(t, T_IN + .3, T_IN + .72) * (1 - ramp(t, T_WORD - .06, T_WORD + .2)); up, tilt = canup(t), cant(t)
        G = Vector(mix((-.98, -.12, base + .16), (-.2, -1.72, base + 1.86), up)); a = -4 + 54 * tilt + 3 * math.sin(t * 5) * (1 - up) * (1 if t < wi.t1 or t > T_OUT else 0)
        Q["hR"] = tuple(G + Vector((0, .1, .13))); Q["elbR"] = (-.6, .5, -.5); CM = T(*G) @ R(a, 0, 0); can.matrix_local = CM
        # left hand: bar -> hanging -> up for joy -> bar
        gb = W2P @ (BAR + Vector((0, .0, .0))); hb = tuple(gb + Vector((0, 0, .13))); rest = hand(d, 1, 1.35, .2, .08); joy = hand(d, 1, 1.5, .3, 1.5 + .03 * math.sin(t * 9))
        rel = ramp(t, wi.t1 + .02, wi.t1 + .4); jo = pulse(t, T_WORD + .3, T_OUT + .02, .3); tk = ramp(t, T_OUT, T_OUT + .38)
        h = mix(hb, rest, rel); h = mix(h, joy, jo); h = mix(h, hb, tk) if t > T_OUT else h; Q["hL"] = h
        on = t <= wi.t1 + .02 or t >= T_OUT + .36; fl["hide"] = not on; P.handL["hide"] = on
        if t > wi.t1 - .3:
            q = ramp(t, wi.t1 - .1, wi.t1 + .5) * (1 - ramp(t, T_WORD, T_WORD + .25)); s = pulse(t, T_WORD + .02, T_WORD + .7, .15); j = pulse(t, T_WORD + .45, T_OUT + .1, .25)
            Q["lean"] = Q.get("lean", 0) + 7 * q - 9 * s - 3 * j; hd = Q.get("head", (0, 0, 0)); Q["head"] = (hd[0] + 14 * q - 16 * s - 6 * j, hd[1] - 14 * q + 14 * j, hd[2] - 5 * j)
        P.pose(Q)
        # plant
        u = spring(t, T_WORD - .04, .75, 1.5); vx = (wi.pose(t)[0] - wi.pose(t - .04)[0]) if t < wi.t1 else (wo.pose(t)[0] - wo.pose(t - .04)[0]) if t > T_OUT else 0
        pl.set(u, t, sway=-.9 * vx + 5 * math.sin((t - T_WORD) * 11) * math.exp(-(t - T_WORD) * 3) * (t > T_WORD)); sq = .07 * math.sin((t - T_WORD) * 20) * math.exp(-(t - T_WORD) * 6) * (t > T_WORD)
        pt.matrix_local = T(0, 0, .6) @ Matrix.Diagonal((1 + sq, 1 + sq, 1 - sq, 1))
        # water: drops on curves from the rose to the soil
        PM = T(*mix((-.98, -.12, base + .16), (-.2, -1.72, base + 1.86), canup(min(t, B)))) @ R(-4 + 54 * cant(min(t, B)), 0, 0); M = P2W @ PM
        for o, j, ph, sz in D:
            u = (t / F0 + ph) % 1; born = t - u * F0; o["hide"] = not (A < born < B)
            an = TAU * j / 6; r = .12 * (j < 6); p = M @ (TIP + Vector((r * math.cos(an), -r * .7 * math.sin(an), r * .7 * math.sin(an)))); q = Vector((-.32 + .3 * math.cos(an) * (j < 6), .3 * math.sin(an) * (j < 6), SOIL + .02))
            pos = lambda v: Vector((p.x + (q.x - p.x) * v, p.y + (q.y - p.y) * v, p.z + .25 * v - (p.z + .25 - q.z) * v * v)); c = pos(u); dr = pos(min(1, u + .04)) - pos(max(0, u - .04))
            o.matrix_local = T(*c) @ dr.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((sz, sz, sz * (.7 + .7 * u), 1))
        for o, ph, an, r in SP:
            u = (t / .32 + ph) % 1; born = t - u * .32; o["hide"] = not (A + F0 < born < B + F0); o.matrix_local = T(-.32 + math.cos(an) * r * u * 1.5, math.sin(an) * r * u * 1.5, SOIL + .06 + 1.5 * u * (1 - u)) @ Matrix.Scale(1 - .5 * u, 4)
        return {"front": [P.root, tr, WR]}
    return st, frame

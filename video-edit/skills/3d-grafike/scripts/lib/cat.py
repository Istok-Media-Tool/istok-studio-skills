"""Felt tabby cat, the model for any new four-legged animal (copy it, change sizes, colours, head).  from cat import *  ->  Cat(), .pose(...)
Axes: forward -Y, up +Z, own left +X, ground z 0. Sitting height ~7 units, standing length ~6."""
from soft import *

O, D, W = "#D07A30", "#96481C", "#EADCC4"                     # orange, dark tabby stripe, cream
L_F1, L_F2, L_TH, L_SH, L_MT = 1.62, 1.58, 1.45, 1.5, 1.15       # front upper / lower, thigh, shin, metatarsus
SPINE_L, TAIL_L = 4.0, 4.0


# ---------------------------------------------------------------- the cat
class Cat:
    def __init__(s, fz=1.):
        s.root = empty("cat"); F = lambda o, k=1.7, l=.075: fuzz(o, 900 * k * fz, l, .0036, lay=.75); m = painted()
        def part(o, fn, k=1.7, l=.075, par=None):
            o.data.materials.clear(); o.data.materials.append(m); w = F(o, k, l); paint(o, fn); paint(w, fn)
            if par is not None: attach(o, par)
            return o, w
        # torso: z = along the spine (0 rump .. neck), -y belly, +y back
        r = [(0, .12, .12), (.12, .55, .55), (.45, .92, .92), (1.0, 1.04, 1.02), (1.8, .93, .95), (2.6, .92, 1.0), (3.2, .86, .93), (3.7, .68, .72), (4.0, .5, .52)]
        o = lump(loft(r, m, "torso", 88, 11, 2.1), .05, 1.4, 1)
        def f(P):
            x, y, z = P.T; a = np.arctan2(np.abs(x), -y)                  # 0 = belly, pi = back
            st = sm(.25, .6, np.sin(z * 8.2 + .9 * np.cos(2 * a) + .5 * np.sin(z * 2.1))) * sm(1.0, 1.7, a)
            return [(O, 1), (D, st), (D, sm(2.75, 3.0, a) * .8), (W, (1 - sm(.62, .95, a + .10 * np.sin(z * 9))) * sm(.3, .9, z))]
        o, w = part(o, f, par=s.root); s.torso = Bend(o, SPINE_L, w)
        # tail
        o = lump(loft([(0, .27, .27), (.6, .29, .29), (2, .27, .27), (3.2, .26, .26), (3.8, .19, .19), (4.0, .04, .04)], m, "tail", 36, 14), .03, 2, 5)
        o, w = part(o, lambda P: [(O, 1), (D, sm(.1, .5, np.sin(P[:, 2] * 8.5))), (W, sm(3.25, 3.45, P[:, 2]))], 2.2, .1, s.root); s.tail = Bend(o, TAIL_L, w)
        # legs: capsules hang from their joint to -z
        def leg(L, a, b, sock, nm, flat=1., band=1.):
            o = lump(capsule(L, a, b, m, nm, flat), .03, 2, len(nm))
            return part(o, lambda P: [(O, 1), (D, band * sm(.35, .7, np.sin(P[:, 2] * 9.5 + 1 + .5 * np.sin(P[:, 0] * 3))) * (1 if nm[:2] in ("th", "fl") else sm(-.35, .1, P[:, 1] + .6 * np.abs(P[:, 0])))), (W, 1 - sm(-L + sock - .08, -L + sock + .08, P[:, 2]) if sock else 0)], par=s.root)[0]
        pad = mat("#C98478", "clay"); s.P = {}
        for sd, q in ((-1, "R"), (1, "L")):
            s.P["fu" + q] = leg(L_F1, .5, .36, 0, "fu" + q, 1.15, .7); s.P["fl" + q] = leg(L_F2, .35, .29, .62, "fl" + q)
            s.P["th" + q] = leg(L_TH, .84, .66, 0, "th" + q, 1.); s.P["sh" + q] = leg(L_SH, .42, .27, 0, "sh" + q); s.P["mt" + q] = leg(L_MT, .27, .27, .9, "mt" + q)
            for g, k in (("fp", 1.), ("hp", 1.06)):                       # paws: origin = ankle, sole at z -.24
                o = sculpt([ball((.36 * k, .42 * k, .25), None, (0, -.12, -.0))] + [ball((.135 * k, .2, .17), None, (x * k, -.47 * k + .07 * abs(x) / .25, -.06)) for x in (-.25, -.085, .085, .25)], m, .03, 3, "paw")
                o = part(o, lambda P: [(W, 1)], 1.7, .05, s.root)[0]; s.P[g + q] = o
                if g == "fp":                                             # pink cushions, seen when the paw waves
                    attach(sculpt([ball((.17, .13, .06), None, (0, -.08, -.235)), ball((.1, .12, .06), None, (-.09, -.03, -.235)), ball((.1, .12, .06), None, (.09, -.03, -.235))], pad, .02, 3), o)
                    for x in (-.24, -.08, .08, .24): attach(ball((.06, .075, .05), pad, (x, -.44 + .07 * abs(x) / .25, -.205)), o)
        s._head(part, m)
        for v in s.P.values(): v.parent = s.root

    def _head(s, part, m):
        s.head = h = empty("head", s.root); A = lambda o, M=None: attach(o, h, M); z0 = .85; y0 = -.2
        o = sculpt([ball((1.2, 1.02, 1.0), None, (0, y0, z0)), ball((.55, .5, .42), None, (-.68, y0 - .28, z0 - .32)), ball((.55, .5, .42), None, (.68, y0 - .28, z0 - .32)),
                    ball((.42, .4, .32), None, (0, y0 - .72, z0 - .3)), ball((.3, .32, .24), None, (0, y0 - .68, z0 - .58))], None or m, .045, 7, "skull")
        def f(P):
            x, y, z = P.T; X = np.abs(x); z = z - z0; fr = 1 - sm(-.3, .1, y)
            M = sm(.35, .5, z) * (np.exp(-(x / .075) ** 2) + np.exp(-((X - .3 - .12 * (z - .4)) / .075) ** 2)) * (1 - sm(.35, .8, y))
            ck = sm(.72, .9, X) * sm(.35, .7, np.sin(z * 11 + X * 2.2 + .6)) * (1 - sm(-.02, .2, z))
            top = sm(.45, .7, z) * sm(.3, .7, np.sin(y * 8)) * sm(.0, .3, y)
            mz = 1 - sm(.88, 1.05, np.hypot(x / .56, (z + .42) / .40)); bl = (1 - sm(.06, .11, X)) * fr * (1 - sm(.0, .4, z)) * sm(-.5, -.3, z)
            return [(O, 1), (D, np.clip(M + ck + top, 0, 1)), (W, np.clip((mz + bl) * fr, 0, 1))]
        part(o, f, 1.7, .07, h)
        mz = sculpt([ball((.27, .22, .21), None, (sd * .19, y0 - 1.0, z0 - .35)) for sd in (-1, 1)] + [ball((.2, .17, .14), None, (0, y0 - .93, z0 - .58))], m, .025, 3, "muzzle"); part(mz, lambda P: [(W, 1)], 1.6, .045, h)
        A(sculpt([ball((.13, .08, .06), None, (0, y0 - 1.2, z0 - .16)), ball((.06, .07, .07), None, (0, y0 - 1.2, z0 - .22))], mat("#C4695F", "clay"), .015, 3))
        dk = mat("#4A2A1E", "clay"); A(tube([(0, y0 - 1.22, z0 - .27), (0, y0 - 1.2, z0 - .42)], .018, dk))
        for sd in (-1, 1):
            A(tube([(0, y0 - 1.2, z0 - .41), (sd * .1, y0 - 1.225, z0 - .5), (sd * .24, y0 - 1.17, z0 - .46)], .02, dk))
            e = A(empty("eye"), T(sd * .45, y0 - .86, z0 + .1) @ R(-4, 0, sd * 22))              # eyes: glass bead, slit pupil, light point, lid
            attach(ball((.255, .16, .27), mat("#2A1A12", "clay", sss=0.)), e, T(0, .035, 0)); attach(ball((.215, .16, .235), mat("#8E9A3A", "gloss", rough=.1)), e)
            attach(ball((.105, .06, .19), mat("#0E0B0A", "gloss"), (0, -.125, 0)), e); attach(ball((.04, .02, .045), mat("#FFFFFF", "glow", e=1.3), (-.07, -.175, .09)), e)
            l = part(sculpt([ball((.275, .255, .29), None)], m, .03, 2, "lid"), lambda P: [(O, 1)], 1.4, .04, e)[0]; attach(tube([(-.22, -.18, -.06), (0, -.3, -.12), (.22, -.18, -.06)], [.02, .028, .02], dk), l); s.__dict__.setdefault("lids", []).append(l)
            q = A(empty("ear")); s.__dict__.setdefault("ears", []).append((sd, q))
            pl = lambda a, b: sculpt([ball((a * (1 - .8 * k / 9) + .035, .1 * (1 - .5 * k / 9), .13), None, (sd * .1 * k / 9, 0, b * k / 9)) for k in np.linspace(0, 9, 26)], m, .03, 5, "ear")
            part(pl(.44, .82), lambda P: [(O, 1), (D, .8 * sm(.65, .8, P[:, 2]))], 1.7, .06, q); i = pl(.27, .55); part(i, lambda P: [("#CE8F78", 1)], 1.2, .05, q); i.matrix_local = T(0, -.065, .05)
            wk = mat("#EFE8DA", "paper")
            for k in range(3): A(tube([(sd * .3, y0 - 1.12, z0 - .3 - .07 * k), (sd * .85, y0 - 1.14, z0 - .2 - .15 * k), (sd * 1.55, y0 - .85, z0 - .2 - .26 * k)], [.013, .011, .005], wk, res=4))
        # collar with a bell covers the neck seam
        c = mat("#2F6E73", "felt"); s.collar = empty("collar", s.root); o = lump(torus(.66, .13, c, T()), .02, 3); attach(o, s.collar); fuzz(o, 900, .05, .0035)
        g = mat("#C39A45", "metal", rough=.3); attach(ball(.2, g), s.collar, T(0, -.84, -.16)); attach(torus(.2, .025, g, T()), s.collar, T(0, -.84, -.16)); attach(box((.05, .06, .16), dk, bev=.01), s.collar, T(0, -1.01, -.24))

    def pose(s, S, paws, mt, head=(0, 0, 0), tail=None, elb=None, wave=0., wroll=0., sit=0., blink=0., ear=0., pitch=0.):
        """S 4x3 bezier of the spine rump->neck; paws {fR fL hR hL: (x,y,z,pitch)} ankles; mt angle of the hind foot from the ground (sit 5, stand 65);
        head nod+down, turn+own left, tilt; tail list of points; wave 0..1 turns the left front paw up with its cushions to us"""
        C = bez(S); s.torso.set(C, lambda u: 1 + .16 * sit * np.exp(-((u - .22) / .17) ** 2)); Tn = np.gradient(C, axis=0); Tn /= np.linalg.norm(Tn, axis=1, keepdims=True)
        at = lambda u: (Vector(C[int(u * 39)]), Vector(Tn[int(u * 39)])); s.reach = {}
        for sd, q in ((-1, "R"), (1, "L")):
            c, t = at(.77); n = t.cross(Vector((1, 0, 0))); H = c + Vector((sd * .56, 0, 0)) - n * .32; p = paws["f" + q]
            K, E = ik3(H, Vector(p[:3]), L_F1, L_F2, (elb or {}).get(q, (sd * .1, 1, 0))); s.reach["f" + q] = (Vector(p[:3]) - H).length - L_F1 - L_F2
            set_bone(s.P["fu" + q], H, K, (0, -1, 0)); set_bone(s.P["fl" + q], K, E, (0, -1, 0)); w = wave if q == "L" else 0
            s.P["fp" + q].matrix_local = T(*E) @ R(0, wroll * w, 0) @ R(p[3] * (1 - w) - 92 * w, 0, 0)
            c, t = at(.17); n = t.cross(Vector((1, 0, 0))); H = c + Vector((sd * (.5 + .12 * sit), 0, 0)) - n * .1; p = paws["h" + q]; a = math.radians(mt[q])
            hk = Vector(p[:3]) + Vector((0, math.cos(a), math.sin(a))) * L_MT; K, E = ik3(H, hk, L_TH, L_SH, (sd * .1, -1, .9 * sit)); s.reach["h" + q] = (hk - H).length - L_TH - L_SH
            set_bone(s.P["th" + q], H, K, (0, -1, 0)); set_bone(s.P["sh" + q], K, E, (0, -1, 0)); A = E - Vector((0, math.cos(a), math.sin(a))) * L_MT
            set_bone(s.P["mt" + q], E, A, (0, -math.sin(a), math.cos(a))); s.P["hp" + q].matrix_local = T(*A) @ R(p[3], 0, 0)
        c, t = at(1.); q = t.to_track_quat('Z', 'Y').to_matrix().to_4x4(); ang = math.degrees(math.atan2(-t.y, t.z))
        s.collar.matrix_local = T(*(c + t * .02)) @ R(ang * .7, 0, 0); s.head.matrix_local = T(*(c - t * .12)) @ R(0, 0, head[1]) @ R(head[0], 0, 0) @ R(0, head[2], 0) @ Matrix.Scale(1.1, 4)
        for sd, e in s.ears: e.matrix_local = T(sd * .68, -.1, 1.55) @ R(6, sd * 20, -sd * (14 + ear * 22))
        for l in s.lids:
            l["hide"] = blink < .05; [q.__setitem__("hide", blink < .05) for q in l.children]; l.matrix_local = T(0, 0, .2 * (1 - blink)) @ Matrix.Diagonal((1, 1, max(.2, blink), 1))
        if tail is not None: s.tail.set(tail)

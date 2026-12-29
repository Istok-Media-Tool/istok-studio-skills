"""Felt red fox.  F = Fox(); F.pose(...) same arguments as Cat.pose; the whole act (walks in, stops, looks, turns, walks out): examples/animal_walks.py.  forward -Y, up +Z, own left +X, ground z 0; about 6.6 high, 9 long with the tail."""
from soft import *

O, D, W = "#D2722E", "#35211C", "#EFE3CF"                    # fox red, sock brown-black, cream
L_F1, L_F2, L_TH, L_SH, L_MT = 1.74, 1.84, 1.45, 1.5, 1.2     # front upper / lower, thigh, shin, metatarsus
SPINE_L, TAIL_L = 4.4, 4.6


class Fox:
    def __init__(s, fz=1.):
        s.root = empty("fox"); F = lambda o, k=1.7, l=.08: fuzz(o, 900 * k * fz, l, .0036, lay=.75); m = painted("foxfelt")
        def part(o, fn, k=1.7, l=.08, par=None):
            o.data.materials.clear(); o.data.materials.append(m); w = F(o, k, l); paint(o, fn); paint(w, fn)
            if par is not None: attach(o, par)
            return o, w
        r = [(0, .12, .12), (.12, .5, .5), (.45, .82, .84), (1.0, .92, .94), (1.8, .8, .84), (2.6, .82, .96), (3.2, .84, .98), (3.75, .72, .8), (4.15, .58, .62), (4.4, .46, .48)]
        o = lump(loft(r, m, "torso", 88, 11, 2.1), .05, 1.4, 1)
        def f(P):
            x, y, z = P.T; a = np.arctan2(np.abs(x), -y)                      # 0 = belly, pi = back
            return [(O, 1), ("#B4581F", sm(2.5, 3., a) * .6), (W, 1 - sm(.55, .8, a - .5 * sm(2.7, 3.6, z) + .07 * np.sin(z * 11)))]
        o, w = part(o, f, 1.9, .1, s.root); s.torso = Bend(o, SPINE_L, w)
        # the brush: thin root, fat middle, cream tip with a ragged border
        o = lump(loft([(0, .2, .2), (.5, .27, .27), (1.3, .5, .5), (2.3, .7, .7), (3.2, .68, .68), (3.9, .47, .47), (4.35, .22, .22), (4.6, .03, .03)], m, "tail", 48, 14), .06, 1.6, 5)
        o, w = part(o, lambda P: [(O, 1), ("#AE521E", .5 * sm(.8, 2.4, P[:, 2])), (W, sm(3.1, 3.3, P[:, 2] + .16 * np.sin(5 * np.arctan2(P[:, 0], P[:, 1]))))], 2.4, .17, s.root); s.tail = Bend(o, TAIL_L, w)
        def leg(L, a, b, sock, nm, flat=1.):
            o = lump(capsule(L, a, b, m, nm, flat), .03, 2, len(nm))
            return part(o, lambda P: [(O, 1), (D, 1 - sm(-L + sock - .12, -L + sock + .12, P[:, 2] + .07 * np.sin(6 * np.arctan2(P[:, 0], P[:, 1])))) if sock else (O, 0)], par=s.root)[0]
        s.P = {}
        for sd, q in ((-1, "R"), (1, "L")):
            s.P["fu" + q] = leg(L_F1, .5, .32, 0, "fu" + q, 1.15); s.P["fl" + q] = leg(L_F2, .31, .235, 1.05, "fl" + q)
            s.P["th" + q] = leg(L_TH, .74, .54, 0, "th" + q); s.P["sh" + q] = leg(L_SH, .38, .23, 0, "sh" + q); s.P["mt" + q] = leg(L_MT, .235, .22, 1.0, "mt" + q)
            for g, k in (("fp", .9), ("hp", .92)):                              # paws: origin = ankle, sole at z -.24
                o = sculpt([ball((.32 * k, .42 * k, .25), None, (0, -.12, 0))] + [ball((.125 * k, .2, .17), None, (x * k, -.49 * k + .07 * abs(x) / .22, -.06)) for x in (-.22, -.075, .075, .22)], m, .03, 3, "paw")
                s.P[g + q] = part(o, lambda P: [(D, 1)], 1.7, .05, s.root)[0]
        s._head(part, m)

    def _head(s, part, m):
        s.head = h = empty("head", s.root); A = lambda o, M=None: attach(o, h, M); z0 = .8
        L = [ball((.98, .92, .86), None, (0, -.1, z0)), ball((.6, .55, .5), None, (0, -.55, z0 - .1))]
        for sd in (-1, 1):                                                      # cheek ruffs: fat at the face, pointed out and down
            L += [ball((.42 * (1 - .75 * u), .34 * (1 - .6 * u), .4 * (1 - .72 * u)), None, (sd * (.58 + .52 * u), -.32 + .28 * u, z0 - .3 - .32 * u)) for u in np.linspace(0, 1, 8)]
        L += [ball((.5 - .28 * u, .3, .42 - .22 * u), None, (0, -.72 - .95 * u, z0 - .18 - .16 * u)) for u in np.linspace(0, 1, 11)]     # long pointed muzzle
        def f(P):
            x, y, z = P.T; X = np.abs(x); v = z - z0
            low = 1 - sm(-.03, .07, v + .24 + .20 * sm(-1.0, -2.0, y) * 1. - .30 * sm(.45, .9, X))                    # cream: under the muzzle, over the cheeks
            return [(O, 1), ("#B4581F", .45 * (1 - sm(.1, .3, X)) * sm(.1, .5, v)), (W, low * (1 - sm(-.05, .22, y)))]
        part(sculpt(L, m, .04, 5, "skull"), f, 1.8, .07, h)
        A(sculpt([ball((.17, .13, .13), None, (0, -1.93, z0 - .27)), ball((.09, .1, .1), None, (0, -1.91, z0 - .36))], mat("#17100E", "gloss", rough=.28), .02, 3))
        dk = mat("#3A211A", "clay")
        for sd in (-1, 1): A(tube([(0, -1.88, z0 - .5), (sd * .13, -1.68, z0 - .56), (sd * .3, -1.35, z0 - .54), (sd * .45, -1.08, z0 - .42)], [.02, .022, .022, .012], dk))
        s.lids, s.ears = [], []
        for sd in (-1, 1):
            e = A(empty("eye"), T(sd * .45, -.765, z0 + .17) @ R(-6, sd * -14, sd * 34))
            attach(ball((.235, .13, .215), mat("#24140E", "clay", sss=0.)), e, T(0, .035, 0)); attach(ball((.19, .14, .18), mat("#8F5518", "gloss", rough=.1)), e)
            attach(ball((.135, .06, .16), mat("#0E0B0A", "gloss"), (0, -.105, 0)), e); attach(ball((.042, .02, .045), mat("#FFFFFF", "glow", e=1.4), (-.055, -.14, .06)), e)
            s.lids.append(part(sculpt([ball((.25, .215, .235), None)], m, .03, 2, "lid"), lambda P: [(O, 1)], 1.4, .04, e)[0])
            attach(tube([(-.2, -.15, -.05), (0, -.262, -.1), (.2, -.15, -.05)], [.018, .026, .018], dk), s.lids[-1])       # the lash line: a closed eye stays visible
            q = A(empty("ear")); s.ears.append((sd, q))
            pl = lambda a, b, d=.12: sculpt([ball((a * (1 - .86 * u) + .03, d * (1 - .5 * u), .13), None, (0, 0, b * u)) for u in np.linspace(0, 1, 26)], m, .03, 5, "ear")
            part(pl(.5, 1.22), lambda P: [(O, 1), (D, np.maximum(sm(.75, .95, P[:, 2]), sm(.0, .06, P[:, 1]) * sm(.15, .4, P[:, 2])))], 1.7, .06, q)
            i = part(pl(.3, .82, .08), lambda P: [("#E6CDB4", 1), (D, .5 * (1 - sm(.05, .4, P[:, 2])))], 1.6, .09, q)[0]; i.matrix_local = T(0, -.085, .04)

    def pose(s, S, paws, mt, head=(0, 0, 0), tail=None, elb=None, blink=0., ear=(0., 0.), perk=0.):
        """S 4x3 bezier of the spine rump->neck; paws {fR fL hR hL: (x, y, z, pitch)} ankles; mt {R L} angle of the hind foot from the ground (stand 65);
        head nod+down, turn+own left, tilt; tail list of points; ear (right, left) twitch 0..1, perk ears up"""
        C = bez(S); s.torso.set(C); Tn = np.gradient(C, axis=0); Tn /= np.linalg.norm(Tn, axis=1, keepdims=True)
        at = lambda u: (Vector(C[int(u * 39)]), Vector(Tn[int(u * 39)])); s.reach = {}
        for sd, q in ((-1, "R"), (1, "L")):
            c, t = at(.72); X = Vector((0, -1, 0)).cross(Vector((0, 0, 1))); X = -X if X.x < 0 else X; n = t.cross(X); H = c + X * sd * .42 - n * .12; p = paws["f" + q]
            K, E = ik3(H, Vector(p[:3]), L_F1, L_F2, (elb or {}).get(q, (sd * .1, 1, 0))); s.reach["f" + q] = (Vector(p[:3]) - H).length - L_F1 - L_F2
            set_bone(s.P["fu" + q], H, K, (0, -1, 0)); set_bone(s.P["fl" + q], K, E, (0, -1, 0)); s.P["fp" + q].matrix_local = T(*E) @ R(p[3], 0, 0)
            c, t = at(.17); n = t.cross(X); H = c + X * sd * .46 - n * .1; p = paws["h" + q]; a = math.radians(mt[q])
            hk = Vector(p[:3]) + Vector((0, math.cos(a), math.sin(a))) * L_MT; K, E = ik3(H, hk, L_TH, L_SH, (sd * .1, -1, 0)); s.reach["h" + q] = (hk - H).length - L_TH - L_SH
            set_bone(s.P["th" + q], H, K, (0, -1, 0)); set_bone(s.P["sh" + q], K, E, (0, -1, 0)); A = E - Vector((0, math.cos(a), math.sin(a))) * L_MT
            set_bone(s.P["mt" + q], E, A, (0, -math.sin(a), math.cos(a))); s.P["hp" + q].matrix_local = T(*A) @ R(p[3], 0, 0)
        c, t = at(1.)
        s.head.matrix_local = T(*(c - t * .1)) @ R(0, 0, head[1]) @ R(head[0], 0, 0) @ R(0, head[2], 0) @ T(0, 0, -.25) @ Matrix.Scale(1.12, 4)
        for (sd, e), w in zip(s.ears, ear): e.matrix_local = T(sd * .6, .0, 1.4) @ R(4 - 6 * perk + 10 * w, sd * (16 - 7 * perk + 16 * w), -sd * (20 + w * 28))
        for sd, l in zip((-1, 1), s.lids):
            l["hide"] = blink < .05; [q.__setitem__("hide", blink < .05) for q in l.children]; l.matrix_local = T(0, 0, .17 * (1 - blink)) @ R(0, sd * 26, 0) @ Matrix.Diagonal((1, 1, max(.2, blink), 1))
        if tail is not None: s.tail.set(tail)

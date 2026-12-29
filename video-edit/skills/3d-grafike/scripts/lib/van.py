"""A small delivery van and a parcel with a bow, plus the driving maths for anything on four wheels.
    V = Van(); V.set(roll=[fr, fl, hr, hl] radians, steer=deg, doors=(right, left) deg, bounce=, pitch=, lean=, squash=)     7.5 long, 4.6 wide, 6 high; origin = ground under the middle
    G = Gift(); G.set(squash, wob)                                                                                            2.5 cube, origin = its bottom
    D = Drive(rear0, heading0, bend(u), dist(t), T, base, r, height(X, Y))   D.at(t) -> 4x4 pose of the ground point in metres, four wheel angles, steer"""
from objs import *
from motion import *
TEAL, CREAM, DARK = "#4F8A88", "#EADFC6", "#2B2623"


def cut(o, c):
    d = o.modifiers.new("b", "BOOLEAN"); d.operation = "DIFFERENCE"; d.object = c; d.solver = "EXACT"; ap(o); bpy.data.objects.remove(c); return o


def smooth_flat(o, deg=35):
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o], selected_editable_objects=[o]): bpy.ops.object.shade_smooth_by_angle(angle=math.radians(deg))
    return o


def rnd(P, r, n=6):
    """polygon with round corners; r = one radius or one per corner"""
    r = r if isinstance(r, (list, tuple)) else [r] * len(P); O = []
    for i, p in enumerate(P):
        p, a, b = np.array(p, float), np.array(P[i - 1], float), np.array(P[(i + 1) % len(P)], float); u, v = (a - p) / np.linalg.norm(a - p), (b - p) / np.linalg.norm(b - p)
        A, B = p + u * r[i], p + v * r[i]
        for k in range(n + 1): q = k / n; O.append(tuple((1 - q) ** 2 * A + 2 * q * (1 - q) * p + q * q * B))
    return O


def side(P, w, m, bev=.1, x=0.):
    """outline in (y, z) seen from the side, w wide along x"""
    o = plate([(y, z) for y, z in P], w, m, "side", bev); o.data.transform(T(x, 0, 0) @ R(0, 0, 90)); return smooth_flat(o)


class Van:
    BASE, RW, RAD = 4.1, 1.95, .92                                             # wheel base, half track, wheel radius
    L, W, H = 7.5, 4.6, 6.0
    def __init__(s):
        s.root = empty("van"); s.b = empty("vb", s.root); A = lambda o, M=None: attach(o, s.b, M); w = s.W / 2
        teal, cream, dark, glass = mat(TEAL, "felt", var=.1), mat(CREAM, "felt", var=.08), mat(DARK, "clay", sss=0.), mat("#24333C", "gloss"); chrome = mat("#B9B2A4", "clay", sss=0., rough=.35); inn = mat("#6B5240", "clay", sss=0.)
        F, B = -3.75, 3.75
        prof = [(B, .75), (B, 6.0), (-1.5, 6.0), (-2.75, 3.65), (F, 3.25), (F, .75)]
        o = side(rnd(prof, [.25, .55, .8, .5, .55, .35]), s.W, teal, .32)
        bx = box((3.9, 5.0, 4.2), None, (0, 2.5, 3.4), bev=.12); o = cut(o, bx)                                    # the load room, open at the back
        for y in (-s.BASE / 2, s.BASE / 2):
            c = loft([(-1, 1.2, 1.2), (1, 1.2, 1.2)], None, "arch", 40, 2); c.data.transform(T(0, y, .86) @ R(0, 90, 0) @ Matrix.Diagonal((1, 1, 4, 1))); o = cut(o, c)
        o.data.materials.clear(); o.data.materials.append(teal); A(smooth_flat(o))
        for q, p in (((3.86, .06, 4.1), (0, .1, 3.4)), ((.06, 3.5, 4.1), (-1.93, 1.9, 3.4)), ((.06, 3.5, 4.1), (1.93, 1.9, 3.4)), ((3.86, 3.5, .06), (0, 1.9, 5.46))): A(box(q, inn, p, bev=.02))
        A(box((3.86, 3.6, .08), mat("#A07A52", "wood"), (0, 1.9, 1.33), bev=.02))
        for sd in (-1, 1): A(box((.78, 2.5, 1.1), inn, (sd * 1.62, 2.05, 1.75), bev=.12))                          # wheel boxes: the back wheels reach above the load floor
        A(box((2.6, 6.6, .5), dark, (0, 0, .95), bev=.1))                                                         # chassis between the wheels
        # cream roof cap and belt
        A(side(rnd([(3.62, 5.86), (3.5, 6.32), (-1.35, 6.32), (-1.75, 5.86)], [.12, .3, .4, .12]), 4.3, cream, .16))
        for sd in (-1, 1):
            A(side(rnd([(3.6, 2.35), (3.6, 2.72), (-3.62, 2.72), (-3.62, 2.35)], .08), .1, cream, .04, sd * (w + .01)))
            A(side(rnd([(-.55, 3.35), (-.55, 5.2), (-1.5, 5.2), (-2.35, 3.6), (-2.35, 3.35)], .22), .1, glass, .04, sd * (w + .0)))   # cab window
            A(tube([(sd * (w + .02), -.3, y) for y in (1.3, 3., 5.4)], .025, dark)); A(tube([(sd * (w + .02), -2.55 + .0, y) for y in (2.1, 2.6, 3.5)], .025, dark))
            A(capsule(.35, .06, .06, chrome), T(sd * (w + .08), -.62, 2.98) @ R(90, 0, 0))
            A(tube([(sd * (w - .05), -2.35, 3.9), (sd * (w + .35), -2.55, 3.95)], .06, dark)); A(ball((.16, .12, .32), teal, (sd * (w + .45), -2.6, 4.05)))
            # the parcel sign on the side
            A(side(rnd([(2.85, 3.3), (2.85, 5.0), (1.05, 5.0), (1.05, 3.3)], .2), .1, mat("#C99A62", "clay", sss=0.), .04, sd * (w + .01)))
            A(box((.12, .26, 1.7), mat("#B4483A", "clay", sss=0.), (sd * (w + .02), 1.95, 4.15), bev=.03)); A(box((.12, 1.8, .26), mat("#B4483A", "clay", sss=0.), (sd * (w + .02), 1.95, 4.15), bev=.03))
            # lights
            A(ball((.42, .2, .42), chrome, (sd * 1.55, F - .02, 2.45))); A(ball((.33, .2, .33), mat("#FFF0C4", "glow", e=.9), (sd * 1.55, F - .1, 2.45)))
            A(box((.22, .14, .75), mat("#B8392C", "gloss"), (sd * 2.08, B + .02, 2.15), bev=.06))
        # windscreen: lies on the sloping front
        n = Vector((0, -2.35, 1.25)).normalized(); a = math.degrees(math.atan2(1.25, 2.35)); pl = plate(rnd([(-1.8, -1.08), (1.8, -1.08), (1.62, 1.0), (-1.62, 1.0)], .28), .1, glass, "ws", .04); pl.data.transform(T(0, -2.14, 4.84) @ R(-a, 0, 0)); A(smooth_flat(pl))
        for x in (-.6, .75): A(tube([(x, -2.72, 3.86), (x + .45, -2.42, 4.35), (x + .75, -2.2, 4.75)], .035, dark))
        A(tube([(-.75, F - .03, 2.2), (-.4, F - .09, 1.97), (0, F - .1, 1.88), (.4, F - .09, 1.97), (.75, F - .03, 2.2)], .06, dark))      # a small smile
        for y, z in ((F - .06, 1.15), (B + .08, 1.0)): A(lump(box((4.5, .36, .46), cream, (0, y, z), bev=.18), .015, 2))
        A(box((1.3, .06, .4), mat("#F3EEDF", "clay", sss=0.), (0, B + .28, 1.02), bev=.02))
        # doors
        s.d = {}
        for sd in (-1, 1):
            e = A(empty("door"), T(sd * 2.06, B - .02, 0)); s.d[sd] = e; q = lambda o: attach(o, e)
            q(box((2.02, .2, 4.35), teal, (-sd * 1.03, .06, 3.42), bev=.09)); q(box((1.3, .1, 1.25), glass, (-sd * 1.03, .15, 4.45), bev=.05)); q(box((2.0, .1, .37), cream, (-sd * 1.03, .15, 2.53), bev=.04))
            q(box((1.7, .06, 3.6), inn, (-sd * 1.03, -.05, 3.4), bev=.03)); q(capsule(.55, .07, .07, chrome)).matrix_local = T(-sd * 1.8, .24, 3.45)
            for z in (2.0, 4.9): q(ball((.13, .13, .22), chrome, (0, .14, z)))
        # wheels: name -> (steering joint, rolling joint)
        s.w = []; tyre, hub, hub2 = mat("#2E2A28", "felt", var=.1), mat(CREAM, "clay", sss=0.), mat("#B4483A", "clay", sss=0.); r = s.RAD
        for x, y in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            j = attach(empty("st"), s.root); q = attach(empty("wh"), j); s.w.append((j, q, x * s.RW, y * s.BASE / 2))
            o = lump(loft([(-.36, r * .8, r * .8), (-.3, r * .95, r * .95), (-.12, r, r), (.12, r, r), (.3, r * .95, r * .95), (.36, r * .8, r * .8)], tyre, "ty", 48, 3), .015, 2); o.data.transform(R(0, 90, 0)); attach(o, q)
            o = loft([(-.4, .55, .55), (-.36, .6, .6), (.36, .6, .6), (.4, .55, .55)], hub, "hb", 36, 2); o.data.transform(R(0, 90, 0)); attach(o, q)
            for k in range(3): attach(box((.86, .16, .98), hub2, (0, 0, 0), (math.radians(60 * k), 0, 0), bev=.05), q)
            attach(ball((.48, .17, .17), hub, seg=20), q)

    def set(s, roll=(0, 0, 0, 0), steer=0., doors=(0., 0.), bounce=0., pitch=0., lean=0., squash=0., hop=0.):
        k = 1 - squash; s.b.matrix_local = T(0, 0, hop + bounce) @ T(0, 0, .9) @ R(pitch, lean, 0) @ Matrix.Diagonal((1 + squash * .4, 1 + squash * .25, k, 1)) @ T(0, 0, -.9)
        for (j, q, x, y), a, f in zip(s.w, roll, (1, 1, 0, 0)):
            j.matrix_local = T(x, y, s.RAD + hop) @ R(0, 0, steer * f); q.matrix_local = Matrix.Rotation(a, 4, "X")
        for sd, a in zip((-1, 1), doors): s.d[sd].matrix_local = T(sd * 2.06, s.L / 2 - .02, 0) @ R(0, 0, sd * a)


class Gift:
    A = 2.5
    def __init__(s, col="#C99A62", rib="#B4483A"):
        s.root = empty("gift"); s.b = empty("gb", s.root); a = s.A; m = mat(col, "paper", var=.1); r = mat(rib, "felt", var=.08); k = lambda o, M=None: attach(o, s.b, M)
        k(lump(box((a, a, a), m, (0, 0, a / 2), bev=.12), .02, 1.4)); k(box((.5, a + .07, a + .07), r, (0, 0, a / 2), bev=.1)); k(box((a + .07, .5, a + .07), r, (0, 0, a / 2), bev=.1)); s.bow = k(empty("bow"), T(0, 0, a + .03)); s.lp = []
        for sd in (-1, 1):
            e = attach(empty("lp"), s.bow); s.lp.append((sd, e)); n = 26; V = []; Fc = []                          # a ribbon loop: a drop-shaped band
            for i in range(n):
                q = TAU * i / n; y = sd * 1.12 * math.sin(q / 2) ** 1.3; z = .12 + .42 * math.sin(q / 2) + .40 * -math.sin(q) * math.sin(q / 2); h = .17 + .15 * math.sin(q / 2)
                V += [(-h, y, z), (h, y, z)]
            for i in range(n - 1): Fc.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
            o = mesh("loop", V, Fc, r); d = o.modifiers.new("s", "SOLIDIFY"); d.thickness = .11; d.offset = 0; ap(o); o.data.transform(R(0, 0, 50)); attach(o, e)
            t = plate([(-.17, 0), (.17, 0), (.24, -1.0), (0, -.82), (-.24, -1.0)], .09, r, "tail", .03); t.data.transform(R(0, 0, 50) @ T(0, sd * .15, .1) @ R(sd * 84, 0, sd * -14)); attach(t, e)
        attach(ball((.27, .27, .22), r, (0, 0, .16)), s.bow)

    def set(s, squash=0., wob=0.):
        s.b.matrix_local = Matrix.Diagonal((1 + squash * .5, 1 + squash * .5, 1 - squash, 1))
        for sd, e in s.lp: e.matrix_local = R(0, 0, 0) @ Matrix.Rotation(-sd * math.radians(wob), 4, Vector((math.cos(math.radians(50)), math.sin(math.radians(50)), 0)))


class Drive:
    """a car on a path: the REAR axle follows the curve, the front follows like in a real car, each wheel turns exactly by the way it has rolled.
    rear0 (X, Y), heading0 (deg, 0 = +X, 90 = +Y) at dist = 0; bend(u) = 1 / radius along the way u (+ = to the left); dist(t) = metres driven at second t (negative = before the spot);
    base, half = wheel base and half track, r = wheel radius (metres); height(X, Y) = height of the ground (a ramp behind the edge)"""
    def __init__(s, rear0, heading0, bend, dist, u0, u1, base, half, r, height=lambda X, Y: 0., du=.002):
        s.dist, s.base, s.r, s.bend = dist, base, r, bend; W = {}; n0, n1 = int(math.floor(u0 / du)), int(math.ceil(u1 / du)); s.n0, s.du = n0, du
        def run(sg, n):
            X, Y, h = rear0[0], rear0[1], math.radians(heading0); L = [(X, Y, h)]; z0 = height(X, Y)
            for i in range(n):
                f = 1.
                for _ in range(2): X1, Y1 = X + sg * du * f * math.cos(h), Y + sg * du * f * math.sin(h); sl = (height(X1, Y1) - height(X, Y)) / (du * f); f = 1 / math.sqrt(1 + sl * sl)
                h += sg * bend(sg * (i + .5) * du) * du * f; X, Y = X + sg * du * f * math.cos(h), Y + sg * du * f * math.sin(h); L.append((X, Y, h))
            return L
        P = run(-1, -n0)[::-1][:-1] + run(1, n1); s.M = []; s.roll = np.zeros((len(P), 4)); s.st = []; prev = None
        for i, (X, Y, h) in enumerate(P):
            zr = height(X, Y); b = base
            for _ in range(4): zf = height(X + b * math.cos(h), Y + b * math.sin(h)); b = math.sqrt(max(1e-6, base ** 2 - (zf - zr) ** 2))
            zf = height(X + b * math.cos(h), Y + b * math.sin(h)); f = Vector((b * math.cos(h), b * math.sin(h), zf - zr)) / base; l = Vector((-math.sin(h), math.cos(h), 0)); up = f.cross(l)
            c = Vector((X, Y, zr)) + f * base / 2; M = Matrix(((l.x, -f.x, up.x, c.x), (l.y, -f.y, up.y, c.y), (l.z, -f.z, up.z, c.z), (0, 0, 0, 1))); s.M.append(M)
            k = bend((n0 + i) * du); s.st.append(math.degrees(math.atan(base * k)))
            Q = [M @ Vector((x * half, y * base / 2, 0)) for x, y in ((-1, -1), (1, -1), (-1, 1), (1, 1))]
            if prev: 
                for j in range(4): s.roll[i, j] = s.roll[i - 1, j] + (Q[j] - prev[j]).length / r
            prev = Q
        s.roll -= s.roll[-n0]

    def at(s, t):
        q = min(len(s.M) - 1.001, max(0., s.dist(t) / s.du - s.n0)); i = int(q); f = q - i; A, B = s.M[i], s.M[i + 1]
        return Matrix.LocRotScale(A.translation.lerp(B.translation, f), A.to_quaternion().slerp(B.to_quaternion(), f), None), list(s.roll[i] * (1 - f) + s.roll[i + 1] * f), s.st[i] * (1 - f) + s.st[i + 1] * f

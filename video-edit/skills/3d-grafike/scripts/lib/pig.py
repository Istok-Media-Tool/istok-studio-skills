"""felt piggy bank. forward -Y, own left +X, ground z 0; about 3.9 high, 5 long.  p = Pig(); p.pose(...)   coin() -> gold coin, disc in the Y-Z plane"""
from soft import *
from p3d import _getco, _setco
PINK, DEEP, ROSE, DARK = "#D8908F", "#B9686C", "#CF6F72", "#2A1614"
HIP = {"fR": (-.78, -1.02), "fL": (.78, -1.02), "hR": (-.8, 1.02), "hL": (.8, 1.02)}      # home places of the feet (x, y)
SLOT = Vector((0, .45, 3.56)); ANK = .34; LEG = 1.0; PIV = .75


def bone(o, a, b, L):
    """like set_bone, and the part (made L long) also stretches from a to b"""
    z = (a - b).normalized(); y = Vector((0, 1, 0)); y = (y - z * y.dot(z)).normalized(); x = y.cross(z); q = (a - b).length / L
    o.matrix_local = Matrix(((x.x, y.x, z.x * q, a.x), (x.y, y.y, z.y * q, a.y), (x.z, y.z, z.z * q, a.z), (0, 0, 0, 1)))


def coin(r=.5, th=.13):
    g = mat("#E8AE35", "metal", rough=.27, var=.05); d = mat("#C98F22", "metal", rough=.4, var=.05); e = empty("coin")
    def disc(R0, h, m):
        o = loft([(-h / 2, R0 * .95, R0 * .95), (-h / 2 + .02, R0, R0), (h / 2 - .02, R0, R0), (h / 2, R0 * .95, R0 * .95)], m, "disc", 64, 3); o.data.transform(R(0, 90, 0)); return o
    attach(disc(r * .96, th * .6, d), e)
    attach(torus(r * .92, th * .5, g, R(0, 90, 0)), e)
    for sd in (-1, 1):                                       # raised star on both faces
        P = [(math.sin(k * TAU / 10) * r * (.56 if k % 2 == 0 else .25), math.cos(k * TAU / 10) * r * (.56 if k % 2 == 0 else .25)) for k in range(10)]
        o = plate(P, .05, g, "star", .015); o.data.transform(T(sd * th * .34, 0, 0) @ R(0, 0, 90)); attach(o, e)
    return e


class Pig:
    def __init__(s, fz=1.):
        s.root = empty("pig"); s.b = empty("pb", s.root); m = painted("pigfelt"); mr = next(n for n in m.node_tree.nodes if n.type == "MAP_RANGE"); mr.inputs["To Min"].default_value = .87; mr.inputs["To Max"].default_value = 1.12; F = lambda o, k=1.7, l=.06: fuzz(o, 900 * k * fz, l, .0034, lay=.75)
        def part(o, fn, par, M=None, k=1.7, l=.06):
            o.data.materials.clear(); o.data.materials.append(m); w = F(o, k, l) if k else None; paint(o, fn)
            if w: paint(w, fn)
            return attach(o, par, M)
        plain = lambda P: [(PINK, 1)]
        # body: a round bank, lighter belly, slot on top
        def fb(P):
            x, y, z = P.T
            q = np.hypot(x / .34, (y - SLOT.y) / .86)
            return [(PINK, 1), ("#E6B3AC", (1 - sm(.9, 1.7, z)) * .8), (DEEP, (1 - sm(.85, 1.15, q)) * sm(2.8, 3.1, z) * .6)]
        o = lump(sculpt([ball((1.56, 1.9, 1.5), None, (0, .1, 2.05)), ball((1.2, 1.0, 1.15), None, (0, -1.0, 2.15))], m, .06, 10, "body"), .05, 1.3, 1)
        V = _getco(o); top = float(V[(np.abs(V[:, 0]) < .12) & (np.abs(V[:, 1] - SLOT.y) < .12)][:, 2].max()); SLOT.z = top + .03
        def surf(y): q = V[(np.abs(V[:, 0]) < .12) & (np.abs(V[:, 1] - y) < .1)]; return float(q[:, 2].max())
        part(o, fb, s.b)
        for q in o.children:                                 # no wool over the slot: hairs that grow there go inside the body
            W_ = _getco(q).reshape(-1, 4, 3); r0 = W_[:, 0]; W_[(np.hypot(r0[:, 0] / .25, (r0[:, 1] - SLOT.y) / .72) < 1) & (r0[:, 2] > 2.5)] -= np.array([0, 0, .6], np.float32); _setco(q, W_.reshape(-1, 3))
        lip = mat("#A9565B", "clay", sss=.1); a, w = .68, .2; L = []
        for k in range(49):
            t = TAU * k / 48; y = SLOT.y + math.cos(t) * a; x = math.copysign(abs(math.sin(t)) ** .6, math.sin(t)) * w; L.append((x, y, surf(y) + .055))
        attach(tube(L, .055, lip, "lip", 8), s.b)
        H, F_ = [], []                                       # the dark opening: a strip that follows the back, just above the felt
        for i, y in enumerate(np.linspace(SLOT.y - a * .97, SLOT.y + a * .97, 25)):
            c = min(1, abs(y - SLOT.y) / a); x = w * max(.02, 1 - c * c) ** .3; H += [(-x, y, surf(y) + .035), (x, y, surf(y) + .035)]
            if i: F_.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
        attach(mesh("hole", H, F_, mat("#120807", "paper", bump=0., var=0.), False), s.b)
        # tail: a curl
        s.tail = empty("tail", s.b); P = [(0, 0, 0), (0, .16, .05)] + [(.17 * math.sin(k * .75), .24 + .055 * k, .17 - .17 * math.cos(k * .75)) for k in range(13)]
        attach(tube(P, [.095] * 9 + [.085, .08, .075, .07, .06, .045], mat(DEEP, "clay", sss=.2), "curl", 8), s.tail)
        # head
        s.h = h = empty("ph", s.b)
        o = sculpt([ball((1.13, 1.0, 1.05), None, (0, -.55, .25)), ball((.42, .36, .36), None, (-.62, -.92, -.12)), ball((.42, .36, .36), None, (.62, -.92, -.12)), ball((.55, .5, .46), None, (0, -1.25, .08))], m, .045, 8, "head")
        fh = lambda P: [(PINK, 1), (ROSE, .75 * np.exp(-(((np.abs(P[:, 0]) - .72) / .24) ** 2 + ((P[:, 2] + .06) / .2) ** 2)) * (P[:, 1] < -.6))]
        part(lump(o, .03, 2, 4), fh, h, k=1.6, l=.05)
        sn = mat("#D07C7D", "clay", sss=.2); o = loft([(0, .56, .47), (.1, .57, .48), (.34, .54, .45), (.42, .47, .385), (.44, .36, .29)], sn, "snout", 48, 5); o.data.transform(R(90, 0, 0)); attach(o, h, T(0, -1.42, .1) @ R(-4, 0, 0))
        for sd in (-1, 1): attach(ball((.085, .06, .13), mat("#7E3A3E", "clay", sss=0.), (sd * .19, -1.86, .13)), h)
        ink = mat("#1A0F0D", "gloss"); s.open, s.happy = [], []
        for sd in (-1, 1):
            e = attach(empty("eye"), h, T(sd * .52, -1.36, .55) @ R(-12, 0, sd * 24)); s.open.append(e)
            attach(ball((.145, .1, .175), ink), e); attach(ball((.04, .02, .045), mat("#FFFFFF", "glow", e=1.4), (-.05, -.095, .065)), e)
            q = attach(empty("smile_eye"), h, T(sd * .52, -1.39, .5) @ R(-12, 0, sd * 24)); s.happy.append(q)
            attach(tube([(-.2, .03, -.03), (-.12, -.03, .11), (0, -.05, .155), (.12, -.03, .11), (.2, .03, -.03)], .045, ink), q)
        s.mouth = attach(tube([(-.32, -1.36, -.34), (-.16, -1.5, -.44), (0, -1.54, -.47), (.16, -1.5, -.44), (.32, -1.36, -.34)], .038, mat("#7E3A3E", "clay")), h)
        s.ears = []
        for sd in (-1, 1):                                   # leaf ears that fold forward, hinge at the base
            e = empty("ear", h); s.ears.append((sd, e))
            pl = lambda a, b, d, nm: sculpt([ball((max(.05, a * math.sin(math.pi * (.32 + .66 * u))), d * (1 - .4 * u), .13), None, (0, -.28 * u * u, b * u)) for u in np.linspace(0, 1, 22)], None, .035, 6, nm)
            part(pl(.44, .82, .13, "ear"), plain, e, k=1.7, l=.05); i = pl(.27, .56, .07, "in"); part(i, lambda P: [("#C77477", 1)], e, T(0, -.105, .1), k=1.2, l=.035)
        # legs: short pegs with clay trotters
        s.leg, s.hoof = {}, {}; hm = mat("#7B4643", "clay", sss=.05, rough=.6)
        for n in HIP:
            s.leg[n] = part(lump(loft([(-LEG - .02, .37, .37), (-LEG * .6, .4, .4), (-.2, .52, .52), (.3, .5, .5), (.5, .2, .2)], m, "leg", 40, 5), .03, 2, len(n)), plain, s.root)
            for q in s.leg[n].children: W_ = _getco(q).reshape(-1, 4, 3); W_[W_[:, 0, 2] < -LEG + .2, 1:] = W_[W_[:, 0, 2] < -LEG + .2, :1]; _setco(q, W_.reshape(-1, 3))      # no wool on the trotter
            s.hoof[n] = attach(join([loft([(0, .37, .37), (.05, .405, .405), (.26, .395, .395), (.32, .35, .35)], hm, "hoof", 40, 4), box((.035, .2, .2), mat("#4A2826", "clay", sss=0.), (0, -.36, .13), bev=.01)]), s.root)

    def pose(s, z=0., sq=0., pitch=0., roll=0., feet=None, head=(0, 0, 0), ear=0., tail=0., happy=0., sway=0.):
        """z lift, sq squash (+ low and wide, - tall), pitch + nose down, roll + to its left; feet {n: (x, y, lift, pitch)} in root axes; head nod+down, turn, tilt"""
        k = 1 - sq; w = k ** -.5; B = T(sway, 0, PIV + z) @ R(pitch, roll, 0) @ Matrix.Diagonal((w, w, k, 1)) @ T(0, 0, -PIV); s.b.matrix_local = B; s.B = B
        s.h.matrix_local = T(0, -1.35, 2.45) @ R(0, 0, head[1]) @ R(head[0], 0, 0) @ R(0, head[2], 0)
        for n, (hx, hy) in HIP.items():
            x, y, l, p = feet[n]; F = T(x, y, l) @ R(p, 0, 0); s.hoof[n].matrix_local = F; a = F @ Vector((0, 0, .17)); H = B @ Vector((hx * .92, hy * .92, 1.38))
            bone(s.leg[n], H, a, LEG)
        for sd, e in s.ears: e.matrix_local = T(sd * .68, -.38, 1.02) @ R(18 + ear, sd * (30 - .25 * ear), -sd * 14)
        s.tail.matrix_local = T(0, 1.9, 2.35) @ R(-8 + .4 * tail, 0, tail) @ Matrix.Scale(1.15, 4)
        for e in s.open: e["hide"] = happy > .5
        for e in s.happy: e["hide"] = happy <= .5

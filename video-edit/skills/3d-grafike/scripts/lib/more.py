"""more ready-made things: a closed hand, gardening, costumes.   from more import *   (after objs and motion)"""
import math
from objs import *
from motion import *


def overalls(s, col="#56708C"):
    """costume extra: Puppet(dict(WITNESS, leg='#56708C', extra=overalls))"""
    d = s.d; t = d["T"]; w, dp = d["SW"], d["D"]; m = mat(col, "felt"); b = mat("#D2A24C", "metal")
    attach(s.F(lump(loft([(-.32, w*.93, dp*1.13), (t*.1, w*.93, dp*1.12), (t*.34, w*.91, dp*1.1), (t*.44, w*.93, dp*1.09)], m, "ov", 48, 5, 2.35), .02, 2)), s.body)
    attach(s.F(sculpt([box((.82, .12, .78), None, (0, -dp*1.06, t*.6), (-.05, 0, 0), bev=.05)], m, .03, 3)), s.body)
    attach(box((.44, .06, .3), mat("#486079", "felt"), (0, -dp*1.06-.09, t*.6), bev=.03), s.body)
    for sd in (-1, 1):
        attach(tube([(sd*.33, -dp*1.12, t*.74), (sd*.4, -dp*1.02, t-.32), (sd*.4, -dp*.4, t-.03), (sd*.4, 0, t+.06), (sd*.38, dp*.8, t-.06), (sd*.3, dp*1.2, t-.5), (sd*.16, dp*1.27, t*.56), (sd*.1, dp*1.2, t*.4)], .072, m), s.body)
        attach(ball((.075, .04, .075), b, (sd*.33, -dp*1.12-.09, t*.75)), s.body)
    collar("#E9DFC9")(s)


def fist(m, r=.21):
    """closed hand around a bar that runs along Y through the origin. Attach it to the PROP, hide the open hand (P.handR["hide"] = True) and
    aim the wrist (hR) about .13 above the grip: then the hand can never leave the handle"""
    L = [ball((r*.95, r*1.0, r*.95), None, (0, 0, .03))]
    for k in range(4):
        L.append(ball((r*1.12, r*.25, r*1.02), None, (0, (k-1.5)*r*.46, -.02)))
    L.append(ball((r*.35, r*.7, r*.3), None, (r*.6, -r*.2, r*.75), (0, 0, .5)))
    return sculpt(L, m, .022, 2, "fist")


def watering_can(col="#5E8C86"):
    """origin = grip of the top handle, spout forward (-Y). returns root, tip (point where the water leaves)"""
    r = empty("can"); m = mat(col, "clay", sss=0., rough=.3, var=.12); d = mat("#3F625E", "clay", sss=0., rough=.35)
    attach(lump(loft([(-1.12, .42, .42), (-1.08, .47, .47), (-.6, .46, .46), (-.36, .42, .42), (-.3, .36, .36)], m, "canb", 48, 5), .015, 2), r)
    attach(torus(.47, .035, d, T(0, 0, -1.05)), r); attach(torus(.39, .035, d, T(0, 0, -.33)), r)
    attach(tube([(0, .4, -.42), (0, .5, -.05), (0, .2, .02), (0, -.2, .02), (0, -.42, -.08), (0, -.36, -.36)], .055, d), r)
    attach(tube([(0, -.36, -.95), (0, -.8, -.8), (0, -1.1, -.3), (0, -1.42, .0)], [.15, .12, .085, .07], m), r)
    tip = Vector((0, -1.58, .15)); o = loft([(-.16, .07, .07), (0, .2, .2), (.05, .2, .2)], d, "rose", 28, 3); o.data.transform(T(*tip) @ R(47, 0, 0)); attach(o, r)
    return r, tip


def trolley():
    """small push cart, bar at BAR (trolley space). returns root, wheels [(joint, x, y)]: turn them by travelled distance / .27"""
    r = empty("trolley"); w = mat("#9C7044", "clay", sss=0., rough=.7, bump=2.); k = mat("#4A3A30", "clay", sss=0., rough=.6); mt = mat("#8A6A48", "metal"); W = []
    for y in (-.62, 0, .62):
        attach(lump(box((2.1, .56, .15), w, (0, y, .52), bev=.04), .012, 2), r)
    for x in (-.72, .72):
        attach(box((.18, 1.8, .13), w, (x, 0, .4), bev=.03), r)
        for y in (-.86, .86):
            e = attach(empty("wh"), r, T(x, y, .27)); o = loft([(-.08, .25, .25), (-.05, .27, .27), (.05, .27, .27), (.08, .25, .25)], k, "w", 36, 2); o.data.transform(R(90, 0, 0)); attach(o, e)
            h = loft([(-.11, .08, .08), (.11, .08, .08)], mt, "hub", 20, 2); h.data.transform(R(90, 0, 0)); attach(h, e)
            for a in (0, 90): attach(box((.4, .175, .055), mat("#C09A66", "clay", sss=0.), (0, 0, 0), (0, math.radians(a), 0), bev=.015), e)
            W.append((e, x, y))
    attach(tube([(-1.0, .85, .5), (-1.12, .85, .9), (-1.85, .85, 3.5), tuple(BAR)], .065, w), r)
    attach(tube([tuple(BAR + Vector((0, -.26, 0))), tuple(BAR + Vector((0, .26, 0)))], .075, k), r)
    return r, W


BAR = Vector((-2.0, .85, 3.9))


def leaf(L, m, m2):
    """felt leaf, grows along +X from the origin, slightly folded"""
    n = 14; V = []; F = []
    for i in range(n + 1):
        u = i / n; hw = L * .30 * math.sin(math.pi * u ** .8) ** .9 + .004
        for j in range(7):
            v = (j - 3) / 3; V.append((L * u, hw * v, .10 * L * abs(v) * math.sin(math.pi * u) + .22 * L * math.sin(1.9 * u) - .22 * L * u * u))
    for i in range(n):
        for j in range(6): a = i * 7 + j; F.append((a, a + 1, a + 8, a + 7))
    o = mesh("leaf", V, F, m); d = o.modifiers.new("s", "SOLIDIFY"); d.thickness = .05; d.offset = 0; ap(o); fuzz(o, 500, .03, .0022, seed=int(L * 100))
    v = tube([(.0, 0, .02), (L * .5, 0, .22 * L * math.sin(.95) - .055 * L + .035), (L * .92, 0, .22 * L * math.sin(1.75) - .186 * L + .03)], [.035, .026, .012], m2); return o, v


class Plant:
    H = 5.2
    """sunflower that grows from a sprout: p = Plant(); p.set(u 0..1, t, sway); place / attach p.root at the soil"""
    def __init__(s, parent=None):
        s.base = empty("plant", parent); s.root = empty("stemroot", s.base); g, g2, dk = mat("#6F9450", "felt"), mat("#8DAE68", "felt"), mat("#577A3E", "felt")
        s.cx = lambda z: .22 * math.sin(z * 1.1)
        s.stem = attach(lump(tube([(s.cx(z), 0, z) for z in np.linspace(0, s.H, 8)], [.13, .125, .12, .115, .11, .1, .09, .085], g), .02, 2), s.root); s.L = []
        for z, a, L, d in ((.55, -28, 1.05, .0), (.95, 205, 1.1, .05), (1.7, 20, 1.3, .1), (2.3, 165, 1.25, .16), (3.0, -35, 1.15, .2), (3.6, 215, 1.0, .25), (4.25, 10, .8, .3)):
            e = attach(empty("lf"), s.root); [attach(o, e) for o in leaf(L, (g, dk)[len(s.L) % 2], g2)]; s.L.append((e, z, a, d))
        f = s.f = attach(empty("flower"), s.root); y1, y2, br = mat("#E0A92F", "felt"), mat("#CC8F25", "felt"), mat("#5B3A24", "felt")
        for ring, (n, r0, L, m) in enumerate(((17, .4, .62, y2), (15, .38, .55, y1))):          # petals in the x-z plane, face to -Y
            for k in range(n):
                a = 360 * k / n + ring * 11; o = ball((.13, .035, L / 2), m, (0, 0, r0 + L / 2 - .04), seg=20); attach(o, f, T(0, -.05 * ring, 0) @ R(0, a, 0) @ R(-14 - 10 * ring, 0, 0))
        c = lump(ball((.46, .2, .46), br, (0, -.06, 0)), .03, 6); fuzz(c, 1800, .05, .003, lay=.5); attach(c, f); attach(ball((.4, .16, .4), g, (0, .14, 0)), f)
    def set(s, u, t, sway=0.):
        """u 0 = small sprout, 1 = grown (may overshoot); each leaf opens a little after the stem has passed it"""
        h = .2 + .8 * u; w = .5 + .5 * min(1.05, u); s.root.matrix_local = R(1.2 * math.sin(t * 1.3), sway + 1.0 * math.sin(t * 1.7), 0)
        s.stem.matrix_local = Matrix.Diagonal((w, w, h, 1))
        for i, (e, z, a, d) in enumerate(s.L):
            q = max(0, (u - d * 1.2) / (1 - d * 1.2)); q = max(q, (.42, .42, .3)[i] if i < 3 else .02); droop = 38 * (1 - min(1, u * 1.5))
            e.matrix_local = T(s.cx(z) * w, 0, z * h) @ R(0, 0, a) @ R(0, -12 + droop + 3 * math.sin(t * 2 + i), 0) @ Matrix.Scale(max(.01, q), 4)
        q = max(.10, min(1.2, (u - .25) / .75)); s.f.matrix_local = T(s.cx(s.H) * w, -.1 * q, s.H * h + .1 * q) @ R(-14, 0, -16) @ Matrix.Scale(q, 4)


def clapperboard(w=1.9, h=1.15, col="#2B2D33"):
    """origin = middle of the slate, face -Y, hinge on its -X end. returns root, stick (joint), set(open degrees), GRIP (its -X edge), TIP (grip on the moving stick, stick space)"""
    r = empty("clapper"); k = mat(col, "clay", sss=0., rough=.5); wh = mat("#F0E8D6", "clay", sss=0., rough=.6); br = mat("#C9A24E", "metal"); red = mat("#C2452D", "clay", sss=0.)
    attach(lump(box((w, .13, h), k, bev=.05), .012, 2), r)
    for z, a, b in ((.18, -.42, .42), (-.12, -.42, .42), (-.36, -.42, .42)):                  # chalk lines
        attach(box(((b - a) * w, .02, .035), wh, ((a + b) / 2 * w, -.075, z), bev=.008), r)
    for x, z0, z1 in ((-.12, -.12, .18), (.17, -.36, -.12)):
        attach(box((.035, .02, z1 - z0), wh, (x * w, -.075, (z0 + z1) / 2), bev=.008), r)
    attach(ball((.075, .03, .075), red, (.33 * w, -.08, .03)), r); attach(box((.3, .02, .06), wh, (-.27 * w, -.08, .03), bev=.01), r); attach(box((.22, .02, .06), wh, (.02 * w, -.08, .03), bev=.01), r)
    H = .24

    def bar(par, x0, z0, s):
        attach(lump(box((w, .15, H), k, (x0 + w / 2, 0, z0 + H / 2), bev=.03), .006, 2), par)
        for i in range(5):                                                                    # slanted white stripes
            x = x0 + .1 + i * w / 5; q = w / 10
            attach(plate([(x, z0 + .025), (x + q, z0 + .025), (x + q + s * .13, z0 + H - .025), (x + s * .13, z0 + H - .025)], .175, wh, bev=.008), par)
    bar(r, -w / 2, h / 2 + .01, .6)
    j = empty("stick", r); hz = h / 2 + .01 + H; bar(j, 0, .015, -.6)
    o = loft([(-.1, .07, .07), (.1, .07, .07)], br, "pin", 20, 2); o.data.transform(R(90, 0, 0)); attach(o, r, T(-w / 2 + .1, 0, hz))

    def st(a):
        M = T(-w / 2, 0, hz) @ R(0, -a, 0); j.matrix_local = M
        return M                                                                             # never read matrix_local back: it is the old one
    st(0); return r, j, st, Vector((-w / 2 - .02, 0, -.12)), Vector((w * .86, 0, H * .55))


def beret(col):
    def f(s, r, z, A):
        m = mat(col, "felt"); M = T(r * .06, r * .1, z + r * .5) @ R(-8, 15, 0)
        A(s.F(lump(loft([(0, r * .98, r * .98), (r * .12, r * 1.02, r * 1.02), (r * .2, r * 1.34, r * 1.32), (r * .36, r * 1.4, r * 1.38), (r * .52, r * 1.12, r * 1.1), (r * .62, r * .6, r * .6), (r * .64, .02, .02)], m, "beret", 48, 5), .05, 1.6), 1.), M)
        A(tube([(0, 0, r * .6), (.02, 0, r * .82)], r * .05, m), M)
    return f


def scarf_extra(col):
    def f(s):
        d = s.d; t = d["T"]; m = mat(col, "cloth", stripe=("#EAD9B0", .3))
        attach(s.F(sculpt([ball((.42, .4, .15), None, (0, 0, t + .03)), ball((.36, .37, .12), None, (0, .02, t + .14)), ball((.14, .12, .13), None, (.2, -.38, t - .04))], m, .03, 3), .6, .03), s.body)
        attach(s.F(lump(box((.27, .09, 1.0), m, (.24, -d["D"] * 1.04 - .05, t - .58), (-.05, -.06, 0), bev=.04), .02, 2), .6, .03), s.body)
    return f


DIRECTOR = dict(skin="#E3B48F", nose="#CF8A6C", hair="#3A2A20", mustache=1, glasses=1, top="#5C8C93", cuff="#6E9DA3", leg="#D8CCB2", shoe="#5A3B28", hat=beret("#A83A2E"), extra=scarf_extra("#D29A3A"), dims=dict(AD, HR=.7))

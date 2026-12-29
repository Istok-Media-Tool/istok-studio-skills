"""Motion helpers: believable walking with planted feet, turns, gestures, flight, falls. Pure math (no bpy)."""
import math

TAU = 2 * math.pi


def ss(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def ramp(t, a, b):
    """0 before a, 1 after b, smooth between"""
    return ss((t - a) / max(1e-6, b - a))


def pulse(t, a, b, soft=0.3):
    """0 -> 1 -> 0 between a and b with soft shoulders"""
    return ramp(t, a, a + soft) * (1 - ramp(t, b - soft, b))


def mix(a, b, u):
    if isinstance(a, (int, float)):
        return a + (b - a) * u
    return tuple(p + (q - p) * u for p, q in zip(a, b))


def spring(t, t0, dur=0.5, bounce=1.4):
    """0 -> 1 with one soft overshoot (growing trees, landing props)"""
    u = min(1.0, max(0.0, (t - t0) / dur)) - 1
    return 1 + (bounce + 1) * u ** 3 + bounce * u * u if t > t0 else 0.0


class Walk:
    """One straight walk on the ground, in FRAME pixels, for a p3d.Puppet.

    w = Walk(puppet.d, scale, (x0, y0), (x1, y1), t0, speed=1.0)
    w.pose(t) -> (px, py, yaw, pose dict); feet stay planted between steps. Before t0 / after w.t1 the puppet stands.
    speed 1.0 = calm adult walk; children 1.15, old people 0.75.  turn = degrees turned from pure profile to the camera."""

    def __init__(s, d, scale, p0, p1, t0, speed=1.0, turn=24, swing=26, lean=4, carry=()):
        s.d, s.sc, s.p0, s.p1, s.t0 = d, scale, p0, p1, t0
        s.leg = d["L1"] + d["L2"]
        s.D = max(1e-3, math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / scale)      # distance in puppet units
        s.S = 0.50 * s.leg                                                     # one step
        n = max(1, round(s.D / s.S))
        s.S = s.D / n                                                          # a whole number of steps
        s.v = 0.98 * s.leg ** 0.5 * 1.15 * speed                               # units / s
        s.T = s.D / s.v + 0.45
        s.t1 = t0 + s.T
        s.yaw = (90 - turn) if p1[0] > p0[0] else -(90 - turn)
        s.swing, s.lean, s.carry = swing, lean, carry

    @classmethod
    def arriving(c, d, scale, p0, p1, t_there, **k):
        """the walk that ENDS at t_there (use it when something must happen on a word). Starts at .t0"""
        w = c(d, scale, p0, p1, 0, **k)
        if w.T > t_there + .02:
            raise ValueError(f"the walk takes {w.T:.1f} s but must end at {t_there:.1f} s: start the scene {w.T - t_there:.1f} s earlier, "
                             f"or stop closer to the edge, or speed up (at most 1.3)")
        w.t0, w.t1 = t_there - w.T, t_there
        return w

    def dist(s, t):
        """travelled distance: eased start and stop"""
        u, a = min(s.T, max(0.0, t - s.t0)), 0.45
        v = s.D / (s.T - a)
        if u < a:
            return v * u * u / (2 * a)
        if u > s.T - a:
            return s.D - v * (s.T - u) ** 2 / (2 * a)
        return v * (u - a / 2)

    def foot(s, x, off):
        """-> (foot position along the path, lift 0..1, pitch)"""
        C, st = 2 * s.S, 0.60
        q = x / C - off
        k = math.floor(q)
        f = q - k
        plant = lambda i: min(s.D, max(0.0, C * (i + off) + st / 2 * C))
        a = plant(k)
        if f < st:
            return a, 0.0, 0.0
        u, b = (f - st) / (1 - st), plant(k + 1)
        if b >= s.D - 1e-6:
            u = min(1., u * 1.32)                                              # the last step lands a little before the body arrives
        if b - a < 1e-6:
            return a, 0.0, 0.0
        e = ss(u)
        return a + (b - a) * e, math.sin(math.pi * u) * min(1, (b - a) / s.S), (26 * math.sin(math.pi * min(1, u * 1.6)) * (1 - u) - 16 * max(0, u - .55) / .45 * (1 - max(0, u - .92) / .08))

    def pose(s, t):
        x = s.dist(t)
        d, Q, hz = s.d, {}, 1e9
        mv = ramp(t, s.t0, s.t0 + .35) * (1 - ramp(t, s.t1 - .4, s.t1))
        # shortening of the step seen in root space: the path direction is the image x axis, the body is turned by `turn`
        ca = math.cos(math.radians(90 - abs(s.yaw)))
        for nm, sd, off in (("R", -1, 0.0), ("L", 1, 0.5)):
            fx, li, pt = s.foot(x, off)
            u, e = (t - s.t0) / .34, s.foot(0., off)[0]
            if e > 1e-6 and u < 1:                                             # the very first step is really made, from the standing place
                u = max(0., u); fx, li, pt = e * ss(u), .8 * math.sin(math.pi * u), 10 * math.sin(math.pi * u)
            u, e = 1 - (s.t1 - t) / .34, s.foot(s.D, off)[0]
            if e < s.D - 1e-6 and u > 0:                                       # the foot that stayed behind is drawn up
                u = min(1., u); fx, li, pt = e + (s.D - e) * ss(u), .8 * math.sin(math.pi * u), 8 * math.sin(math.pi * u)
            y = -(fx - x) * ca
            side = sd * (d["HW"] * (1 - .25 * mv)) + (fx - x) * math.sin(math.radians(90 - abs(s.yaw))) * (1 if s.yaw > 0 else -1)
            z = d["SOLE"] + .30 * s.leg / 3.1 * li
            Q["ft" + nm] = (side, y, z, pt)
            hz = min(hz, z + .12 + math.sqrt(max(.2, (s.leg * .992) ** 2 - y * y - (side - sd * d["HW"]) ** 2)))
            if nm not in s.carry:
                Q["h" + nm] = ("swing", 0)
        rel = {n: Q["ft" + n][1] / (.6 * s.S) for n in "RL"}
        for nm, ot in (("R", "L"), ("L", "R")):
            if nm not in s.carry:
                Q["h" + nm] = ("swing", -s.swing * rel[ot] * mv - 3)
        Q["hip"] = (0, min(hz, s.leg + d["SOLE"] + .09) - .02)
        Q["lean"] = s.lean * mv
        Q["twist"] = 4 * rel["R"] * mv
        k = x / s.D
        return s.p0[0] + (s.p1[0] - s.p0[0]) * k, s.p0[1] + (s.p1[1] - s.p0[1]) * k, s.yaw, Q


def stand(d, t=0.0, seed=0.0, **over):
    """a living stand: breathing, tiny weight shift. over = pose keys to replace"""
    b = math.sin(t * 1.7 + seed)
    Q = dict(hip=(0, d["L1"] + d["L2"] + d["SOLE"] + .06 + .012 * b), sway=.8 * math.sin(t * .8 + seed),
             head=(1.2 * b, 3 * math.sin(t * .6 + seed), 1.5 * math.sin(t * .9 + seed)), hR=("swing", 2 * b), hL=("swing", -2 * b))
    Q.update(over)
    return Q


def blend(A, B, u):
    """mix two pose dicts; hands given in different forms switch at the middle, so give both as (x, y, z) when it must be smooth"""
    if u <= 0:
        return dict(A)
    if u >= 1:
        return dict(B)
    Q = dict(A if u < .5 else B)
    for k in set(A) & set(B):
        a, b = A[k], B[k]
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            Q[k] = mix(a, b, u)
        elif isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b):
            if isinstance(a[0], str):
                if a[0] == b[0]:
                    Q[k] = (a[0], mix(a[1], b[1], u))
            elif not isinstance(b[0], str):
                Q[k] = mix(a, b, u)
    return Q


def turn_step(d, t, t0, dur, Q):
    """little lifted steps while the body turns on the spot (call when yaw changes), modifies the feet of Q"""
    u = (t - t0) / dur
    if 0 < u < 1:
        for nm, sd, a, b in (("R", -1, 0, .55), ("L", 1, .45, 1)):
            v = min(1, max(0, (u - a) / (b - a)))
            f = list(Q.get("ft" + nm, (sd * d["HW"], 0, d["SOLE"], 0)))
            f[2] += .16 * math.sin(math.pi * v)
            Q["ft" + nm] = tuple(f)
    return Q


def hand(d, sd, x, y, z):
    """hand target in body proportions: x = sideways (1 = shoulder), y = forward (1 = straight ahead at arm's length),
    z = height (0 hip, 1 shoulder, 1.4 above the head). sd -1 = the character's right hand (image left when it faces us)"""
    base = d["L1"] + d["L2"] + d["SOLE"]
    return (sd * x * d["SW"], -y * (d["UA"] + d["FA"]) * .95, base + z * d["T"])


def kick(t, a, up, dn):
    """0 -> 1 at the moment a (in `up` seconds) -> 0 (in `dn` seconds): a push, a landing, a blink"""
    return 0. if t < a - up or t > a + dn else (ss((t - a + up) / up) if t < a else 1 - ss((t - a) / dn))


def ring(t, a, f, d):
    """what trembles after a hit at a: f swings per second, dies out in about d seconds"""
    return math.sin(2 * math.pi * f * (t - a)) * math.exp(-(t - a) / d) if t > a else 0.


def hops(t, H, x, yaw):
    """H = [(t0, t1, x0, x1, yaw0, yaw1, height)...] -> x, yaw, height in units, u 0..1 inside the hop or None on the ground; x, yaw = before the first hop"""
    for a, b, x0, x1, y0, y1, h in H:
        if t >= b:
            x, yaw = x1, y1
        elif t > a:
            u = (t - a) / (b - a)
            return mix(x0, x1, u), mix(y0, y1, ss(u)), 4 * h * u * (1 - u), u
    return x, yaw, 0., None


def trot(d, off, S=1.12):
    """one leg of a four-legged walk: d = distance the body has gone (units), S = length of one step, off = 0 for one diagonal pair
    (front right + hind left), .5 for the other -> where this foot stands along the path, lift 0..1, pitch. Planted between steps"""
    C, st = 2 * S, .56
    q = d / C - off
    k = math.floor(q)
    f = q - k
    pl = lambda i: max(0., C * (i + off) + st / 2 * C)
    a, b = pl(k), pl(k + 1)
    if f < st:
        return a, 0., 0.
    u = (f - st) / (1 - st)
    return a + (b - a) * ss(u), math.sin(math.pi * u) * min(1, (b - a) / S), 30 * math.sin(math.pi * min(1, u * 1.5)) * (1 - u)

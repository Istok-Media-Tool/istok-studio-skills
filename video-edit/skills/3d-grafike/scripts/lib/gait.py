"""Four planted feet under a body that walks ANY path (straight, curve, turn on the spot, stops, starts).  Pure math.
g = Gait(v, yaw, HOME, moves=[(t0, t1), ...], T=6, C=3.8);  g.at(t) -> X, Y, yaw, phase;  g.foot(n, t) -> x, y (body axes), lift 0..1, u, rel
v(t) speed in units / s along the nose, yaw(t) degrees, HOME {n: (x, y)} feet places in body axes, moves = when it walks, C = body travel in one full cycle"""
import math
import numpy as np
from motion import ss
OFF = dict(hL=0., fR=.06, hR=.5, fL=.56)                 # a trot, the hind foot lands a little before the diagonal front one
rot = lambda a, x, y: (x * math.cos(math.radians(a)) - y * math.sin(math.radians(a)), x * math.sin(math.radians(a)) + y * math.cos(math.radians(a)))


class Gait:
    def __init__(s, v, yaw, home, moves, T, C=3.8, st=.55, off=OFF, arm=1.5, longest=.32):
        s.h = h = 1 / 500; a0 = min(0., moves[0][0]); n = int((T - a0) / h) + 500; s.t = a0 + np.arange(n) * h; s.home = home
        s.V = np.array([v(t) for t in s.t]); s.Yaw = np.array([yaw(t) for t in s.t]); r = np.radians(s.Yaw)
        s.X = np.cumsum(s.V * np.sin(r)) * h; s.Y = -np.cumsum(s.V * np.cos(r)) * h
        z = int(round(-a0 / h)); s.X -= s.X[z]; s.Y -= s.Y[z]                    # it is already walking when the scene starts at t = 0
        w = np.abs(np.gradient(r, h)) * arm; s.ph = np.cumsum(np.hypot(s.V, w)) * h / C
        s.steps = {q: [] for q in home}; s.first = {}
        for q in home:
            t_, last = moves[0][0], None; s.first[q] = s.place(q, t_)
            free = t_
            for a, b in moves:
                pa, pb = s.at(a)[3], s.at(b)[3]; o = off[q]
                for k in range(-1, int(pb - pa) + 2):
                    p0, p1 = pa + k + o + st, pa + k + 1 + o
                    if p1 <= pa + .12 or p0 >= pb - .03: continue
                    t0 = max(a, free, s.when(max(p0, pa))); t1 = min(max(s.when(min(p1, pb)), t0 + .2), t0 + longest)
                    to = s.place(q, min(b, s.when(min(pb, p1 + st / 2)))); s.steps[q].append((t0, t1, to)); free = t1
                end = s.place(q, b); lastp = s.steps[q][-1][2] if s.steps[q] else s.first[q]
                if math.dist(end, lastp) > .06:                      # a foot that stopped behind is drawn up
                    t0 = max(free + .02, b - .12); s.steps[q].append((t0, t0 + .24, end)); free = t0 + .24

    def when(s, p): return float(np.interp(p, s.ph + np.arange(len(s.ph)) * 1e-9, s.t))

    def at(s, t): return tuple(float(np.interp(t, s.t, A)) for A in (s.X, s.Y, s.Yaw, s.ph))

    def place(s, q, t):
        X, Y, y, _ = s.at(t); a, b = rot(y, *s.home[q]); return X + a, Y + b

    def foot(s, q, t):
        cur, li, u = s.first[q], 0., None
        for a, b, to in s.steps[q]:
            if t >= b: cur = to
            elif t > a:
                u = (t - a) / (b - a); d = math.dist(cur, to); e = ss(u); cur = (cur[0] + (to[0] - cur[0]) * e, cur[1] + (to[1] - cur[1]) * e); li = math.sin(math.pi * u ** .85) * min(1, .35 + d / 2.4); break
            else: break
        X, Y, y, _ = s.at(t); x, y_ = rot(-y, cur[0] - X, cur[1] - Y); return x, y_, li, u, y_ - s.home[q][1]

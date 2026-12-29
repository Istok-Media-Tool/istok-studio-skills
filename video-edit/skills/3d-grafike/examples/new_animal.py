"""EXAMPLE 5 - an animal made from nothing (lib/cat.py + lib/soft.py), vertical 1080x1920: an orange felt cat jumps on the table, sits, looks at us,
waves on the word, leaps off.  Shows: poses as curves of the spine, feet that stay on their place of the table while the body turns, a tail, blinks."""
import math, numpy as np
from objs import *
from motion import *
from cat import *
FPS = 25
N = 188
SCALE = 108
FEET = (455, 1712)
T_LAND, T_WORD, T_DOWN = .72, 3.6, 5.05            # scene starts at 2.4 s, the word is at 6.0 s
T_UP, T_LEAP = 5.65, 6.75
Y_IN, Y_SIT, Y_OUT = 76., 27., -80.
S_ = lambda *p: np.array([(0, y, z) for y, z in p], float)
STAND = S_((1.95, 2.75), (.75, 3.35), (-.6, 3.1), (-1.75, 3.7))
LAND = S_((1.9, 2.75), (.8, 2.9), (-.7, 2.0), (-1.95, 2.55))
CROUCH = S_((1.75, 2.0), (.8, 2.5), (-.5, 2.1), (-1.75, 2.6))
SIT = S_((.8, .85), (1.4, 2.35), (.2, 3.1), (-.5, 4.15))
UPAIR = S_((1.75, 1.7), (.75, 2.75), (-.55, 3.0), (-1.65, 3.95))
DNAIR = S_((1.9, 3.1), (.75, 3.35), (-.65, 2.6), (-1.9, 2.75))
G = .25                                             # ankle height on the ground
FS, HS = (.42, -1.4), (.62, 1.75)                   # planted places standing: front, hind (x, y)
FT, HT = (.36, -1.12), (.92, -.2)                  # sitting
AIR_UP = dict(f=(.42, -2.9, 2.0, -15), h=(.5, 3.3, .3, 70), mt=20.)
AIR_DN = dict(f=(.42, -2.5, .55, 0), h=(.55, .9, 1.35, 20), mt=55.)
rot = lambda a, x, y: (x * math.cos(math.radians(a)) - y * math.sin(math.radians(a)), x * math.sin(math.radians(a)) + y * math.cos(math.radians(a)))
bump = lambda t, a, w: math.exp(-((t - a) / w) ** 2)


def keys(t, K):
    if t <= K[0][0]: return K[0][1]
    for (a, A), (b, B) in zip(K, K[1:]):
        if t < b: return mix(A, B, ss((t - a) / (b - a))) if isinstance(A, float) else A + (B - A) * ss((t - a) / (b - a))
    return K[-1][1]


SPK = [(0, UPAIR), (.28, UPAIR), (T_LAND - .1, DNAIR), (T_LAND + .1, LAND), (T_LAND + .42, STAND), (1.95, SIT), (T_UP, SIT), (6.25, STAND), (T_LEAP - .1, CROUCH), (T_LEAP + .12, UPAIR), (T_LEAP + .5, UPAIR), (T_LEAP + .8, DNAIR)]
YAW = [(0., Y_IN), (1.12, Y_IN), (1.85, Y_SIT), (T_UP, Y_SIT), (6.4, Y_OUT)]
# every step: foot, start, end, place (in the body frame of the yaw it has when it arrives)
STEPS = dict(fR=[(1.18, 1.42, FT, Y_SIT), (5.82, 6.08, FS, Y_OUT)], fL=[(1.42, 1.66, FT, Y_SIT), (5.98, 6.26, FS, Y_OUT)],
             hR=[(1.28, 1.56, HT, Y_SIT), (6.1, 6.38, HS, Y_OUT)], hL=[(1.52, 1.8, HT, Y_SIT), (5.9, 6.18, HS, Y_OUT)])


def foot(q, t, yaw):
    """a foot on the table stays on its place of the TABLE while the body turns above it"""
    sd = -1 if q[1] == "R" else 1; first = FS if q[0] == "f" else HS; cur = rot(Y_IN, sd * first[0], first[1]); z = 0; pt = 0.
    for a, b, p, y in STEPS[q]:
        to = rot(y, sd * p[0], p[1])
        if t >= b: cur = to
        elif t > a:
            u = (t - a) / (b - a); cur = mix(cur, to, ss(u)); z = .42 * math.sin(math.pi * u); pt = 22 * math.sin(math.pi * u) * (1 - u)
    x, y = rot(-yaw, *cur); return (x, y, G + z, pt)


def build():
    st = Stage(pitch=13, key=(-4, -3.4, 5.6), e=2.9, soft=.32, amb=(.86, .82, .76), amb_e=.32, fill=.28, rim=.9, samples=40, size=(1080, 1920))
    st.ground(-700, 1500, 1514, 1990)
    c = Cat()

    def frame(k):
        t = k / FPS; sit = ramp(t, 1.3, 1.95) * (1 - ramp(t, T_UP, 6.2)); yaw = keys(t, YAW); S = keys(t, SPK).copy(); br = math.sin(t * 2.1)
        # the jump: straight line in x, parabola in height
        x, y = FEET; air = 0.
        if t < T_LAND:
            u = (t + .1) / (T_LAND + .1); x = FEET[0] - 1150 * (1 - u); y = FEET[1] - 4 * 300 * u * (1 - u) * (1 - .0 * u); air = 1.
        elif t > T_LEAP:
            u = (t - T_LEAP) / .85; x = FEET[0] - 1500 * u; y = FEET[1] - 4 * 330 * u * max(0, 1 - u); air = ramp(t, T_LEAP, T_LEAP + .12)
        q = t - T_LAND
        if q > 0: S[:, 2] -= np.array([.1, .3, .55, .5]) * math.exp(-q * 7) * math.sin(q * 14) * .8; S[:, 1] -= .35 * math.exp(-q * 5) * math.sin(min(q * 10, math.pi))
        S[1:, 2] += .025 * br * np.array([.6, 1, 1.]); w = pulse(t, T_WORD - .32, T_DOWN + .45, .36); S[3, 0] -= .22 * w; S[2, 0] -= .14 * w
        a = keys(t, [(0., 0.), (.25, 0.), (.6, 1.), (T_LEAP, 1.), (T_LEAP + .01, 0.), (T_LEAP + .45, 0.), (T_LEAP + .8, 1.)]); P, mt = {}, {}
        for n in ("fR", "fL", "hR", "hL"):
            sd = -1 if n[1] == "R" else 1; A = mix(AIR_UP[n[0]], AIR_DN[n[0]], a); A = (sd * A[0], A[1] + sd * .16, A[2] + sd * .08, A[3]); g = foot(n, t, yaw)
            v = (air if n[0] == "f" else ramp(t, T_LEAP + .04, T_LEAP + .2)) if t > 1 else (1 - ramp(t, T_LAND - (.14 if n[0] == "f" else .08), T_LAND) if air else 0.); P[n] = mix(g, A, v)
            if n[0] == "h":
                z = g[2] - G; on = 62 - 57 * (ramp(t, 1.28, 1.56) if n[1] == "R" else ramp(t, 1.52, 1.8)) * (1 - ramp(t, 5.9, 6.3)); mt[n[1]] = mix(on, mix(AIR_UP["mt"], AIR_DN["mt"], a), v)
        if n and w > 0:                                                  # the wave: up beside the cheek, three calm swings
            sw = math.sin(TAU * 1.55 * (t - T_WORD)) * ramp(t, T_WORD - .05, T_WORD + .2) * (1 - ramp(t, T_DOWN - .1, T_DOWN + .15)); up = (1.62 + .3 * sw, -1.45, 4.35 + .06 * abs(sw), 0)
            P["fL"] = mix(P["fL"], up, w)
        else: sw = 0.
        look = ramp(t, 1.75, 2.15) * (1 - ramp(t, T_UP + .05, T_UP + .5)); face = mix(yaw - (12 if t < 1.2 else 0), 2 + 5 * math.sin(t * .8), look)
        nod = mix(mix(4, 14 * bump(t, T_LAND + .1, .2) + 4, 1.), -9 + 1.5 * br, look); tilt = 9 * w + 5 * pulse(t, 2.5, 3.3, .3)
        # tail: a line built from a direction that turns along it
        p = np.array(S[0]) + (S[0] - S[1]) / np.linalg.norm(S[0] - S[1]) * -.12; ud = air if t > 1 else 1 - ramp(t, T_LAND - .2, T_LAND + .24); T_ = [p]; sws = ramp(t, 2.0, 2.5); M = 24
        for i in range(M):
            s_ = i / (M - 1); wv = math.sin(TAU * .62 * t - 2.6 * s_)
            el_sit = -28 * (1 - ss(s_ / .22)) + (78 - 14 * sws) * ss((s_ - .5 + .2 * sws) / .5) + 58 * sws * wv * ss((s_ - .15) / .6); az_sit = 84 * ss(s_ / .4) - 12 * s_ + 24 * wv * s_
            el_st = 34 + 60 * ss(s_ * 1.2) - 34 * ss((s_ - .6) / .4) + 8 * wv; az_st = 16 * wv * s_
            el_air = (6 + 26 * s_) * (1 - a) + a * (40 + 20 * s_); el = mix(mix(el_st, el_sit, sit), el_air, ud); az = mix(mix(az_st, az_sit, sit), 0, ud)
            e_, z_ = math.radians(el), math.radians(az); p = p + 4. / M * np.array([-math.sin(z_) * math.cos(e_), math.cos(z_) * math.cos(e_), math.sin(e_)])
            if ud < .5: p[2] = max(p[2], .3)
            T_.append(p)
        bl = max(bump(t, 2.35, .07), bump(t, 4.45, .07), bump(t, 5.5, .07), .75 * bump(t, T_LAND + .06, .06)); bl = bl if bl > .15 else 0
        elb = {"L": tuple(mix((.1, 1, 0), (.75, .35, -1), w))}
        c.pose(S, P, mt, (nod, face - yaw, tilt), T_, elb, wave=ramp(w, .25, .85), wroll=16 * sw + 6, sit=sit, blink=bl, ear=bump(t, 2.9, .1) + bump(t, 3.12, .08))
        bad = {q: round(v, 2) for q, v in c.reach.items() if v > .02 and not air}
        if bad: print("REACH", k, bad, flush=True)
        st.place(c.root, x, y, SCALE, yaw, ground=FEET[1])
        return {"front": [c.root]}
    return st, frame

"""A round animal hops in, gets three coins (each with its own reaction), turns through the camera and trots out on four legs.
Copy it, change ROW / X0 (where it stands), SC (pixels per unit), COINS (the word times) and the grade of your shot."""
from objs import *
from motion import *
from mathutils import Matrix, Vector
import pig
from pig import *
FPS = 25
N = 175
SC = 92
ROW = 992; X0 = 268                                     # where she stands
Y_IN, Y_ST, Y_OUT = 74., 46., -70.
COINS = (2.08, 3.08, 4.12)                              # the coin touches the slot
FALL = .62
HOPS = [(-.16, .36, -385, -30, Y_IN, Y_IN, 1.25), (.50, .98, -30, X0, Y_IN, Y_ST, 1.05),          # t0 t1 x0 x1 yaw0 yaw1 height
        (4.42, 4.72, X0, X0, Y_ST, Y_ST, .62), (5.10, 5.34, X0, X0, Y_ST, -14., .42), (5.46, 5.70, X0, X0, -14., Y_OUT, .42)]
T_GO, T_END, X_END = 5.80, 7.12, -345
rot = lambda a, x, y: (x * math.cos(math.radians(a)) - y * math.sin(math.radians(a)), x * math.sin(math.radians(a)) + y * math.cos(math.radians(a)))
track = lambda t: hops(t, HOPS, HOPS[0][2], HOPS[0][4])


S_ = 1.12                                               # one trot step in units
def go(t):
    """trot out: distance (units, eased start) """
    v = (X0 - X_END) / SC / (T_END - T_GO - .15); u = max(0, t - T_GO); return v * u * u / .6 if u < .3 else v * (u - .15)


def state(t):
    x, yaw, z, u = track(t); sq = pitch = roll = sway = 0.; nod = turn = tilt = 0.
    for i, (a, b, x0, x1, y0, y1, h) in enumerate(HOPS):
        big = min(1, h / .9)
        sq += .15 * big * kick(t, a - .05, .14, .07) + .19 * big * kick(t, b + .06, .06, .18) - .08 * big * ring(t, b + .20, 2.6, .16)       # crouch, landing, one soft rebound
        if u is not None and a < t < b: sq -= .10 * big * math.sin(math.pi * u); pitch += (11 * (2 * u - 1) if x1 != x0 else 7 * (2 * u - 1)); nod += -10 * math.sin(math.pi * u)
        pitch += 2 * big * kick(t, b + .06, .06, .2) * (x1 != x0)
    for i, c in enumerate(COINS):                       # she looks up, the coin drops, she takes the weight, she is happy
        lk = ramp(t, c - FALL - .18, c - FALL + .12) * (1 - ramp(t, c - .06, c + .08)); nod -= 19 * lk; tilt += 6 * lk * (1, -1, 1)[i]
        sq += .16 * kick(t, c + .10, .07, .13) - .09 * ring(t, c + .23, 3., .17)
        nod += 7 * kick(t, c + .1, .07, .16)
    j1 = pulse(t, COINS[0] + .24, COINS[0] + .84, .15); roll += 6.5 * j1 * math.sin(TAU * 3.4 * (t - COINS[0] - .24)); tilt += 6 * j1 * math.sin(TAU * 3.4 * (t - COINS[0] - .33))
    j2 = pulse(t, COINS[1] + .24, COINS[1] + .86, .15); w2 = math.sin(TAU * 1.75 * (t - COINS[1] - .24)); sway += .16 * j2 * w2; tilt -= 13 * j2 * w2; roll += 4 * j2 * w2; sq -= .05 * j2 * abs(w2)
    lean = pulse(t, 1.1, 4.5, .4); pitch += 3 * lean
    br = math.sin(t * 2.3) * ramp(t, 1.2, 1.7) * (1 - ramp(t, T_GO, T_GO + .2)); sq += .008 * br; nod += 1.2 * br
    if t > T_GO:
        d = go(t); mv = ramp(t, T_GO, T_GO + .3); ph = d / S_; z += .10 * mv * abs(math.sin(math.pi * ph)); roll += 3.5 * mv * math.cos(math.pi * ph); pitch += 2.5 * mv * math.sin(TAU * ph); nod += -4 * mv + 3 * mv * math.sin(TAU * ph + 1); x -= d * SC
    turn += -14 * ramp(t, 4.86, 5.05) * (1 - ramp(t, 5.3, 5.7))                                                            # the head starts the turn
    happy = 1. if any(c + .2 < t < c + e for c, e in zip(COINS, (.86, .88, .86))) else 0.
    return x, yaw, z, u, sq, pitch, roll - 9 * lean, sway, (nod, turn, tilt), happy


def build():
    st = Stage(pitch=13, key=(-3.6, -3.6, 5.6), e=2.3, soft=.46, amb=(.86, .81, .74), amb_e=.56, fill=.3, rim=.7, samples=40)
    st.ground(-700, 1500, 852, 1300)
    P = Pig(); C = [attach(coin(), P.root) for _ in COINS]
    # ears and tail follow with a spring: simulated once
    ear, tl = [], []; e = ve = 0.; q = 0.; prev = None; h = 1 / 200
    def hz(t): s_ = state(t); return s_[2] + 2.6 * (1 - s_[4])
    for i in range(int(N / FPS / h) + 9):
        t = i * h; acc = (hz(t + .02) - 2 * hz(t) + hz(t - .02)) / .0004; acc = max(-60, min(60, acc)); ve += (-(2 * math.pi * 3.2) ** 2 * e - 11 * ve + acc * 22) * h; e += ve * h; ear.append(max(-26, min(34, e)))

    def frame(k):
        t = k / FPS; x, yaw, z, u, sq, pitch, roll, sway, head, happy = state(t); feet = {}
        for n, (hx, hy) in HIP.items():
            if t > T_GO:                                 # planted on the TABLE, not on the body
                d = go(t); f, l, p = trot(d, 0. if n in ("fR", "hL") else .5, S_); hw = rot(yaw, hx, hy); gx, gy = rot(-yaw, hw[0] - (f - d), hw[1]); feet[n] = (gx, gy, .42 * l, p)
            elif u is not None:                          # in the air: they leave last and reach for the table first
                tuck = math.sin(math.pi * u) ** .8; fr = n[0] == "f"; far = 1 if z and abs(yaw - Y_IN) < 40 and t < 1 else .4
                feet[n] = (hx * (1 + .05 * tuck), hy + (-.45 if fr else .5) * far * tuck * (1 if (u > .3) == fr or True else 1), max(0., z - .02 + (.18 if fr else .05) * tuck * far), (-22 if fr else 34) * far * tuck)
            else: feet[n] = (hx, hy, 0., 0.)
        P.pose(z, sq, pitch, roll, feet, head, ear[min(len(ear) - 1, int(t * 200))], 26 * math.sin(TAU * 3.6 * t) * max(pulse(t, COINS[0] + .15, COINS[0] + .95, .15), pulse(t, COINS[1] + .15, COINS[1] + .95, .15), pulse(t, COINS[2] + .15, 5.0, .15)) + 7 * math.sin(t * 5), happy, sway)
        st.place(P.root, x, ROW, SC, yaw); out = [P.root]
        for c, tc, tw in zip(C, COINS, (1.25, -1.5, 1.25)):
            a = tc - FALL
            if not a <= t < tc + .12: continue
            # free fall in the figure's own upright axes, straight into the slot; the disc turns and is in the plane of the slot when it arrives
            top = P.B @ pig.SLOT; u_ = (t - a) / FALL; H = 8.6; r_ = .5
            v1 = 2 * H / FALL * .92; zc = H * (1 - .16 * u_ - .84 * u_ * u_) + r_ if u_ < 1 else r_ - 1.35 * (t - tc) / .1
            ang = 360 * tw * (1 - min(1, u_ / .86)); bx = P.B.to_quaternion().to_matrix().to_4x4(); k_ = ramp(t, tc - .12, tc)
            M = T(top.x, top.y, top.z) @ Matrix.Identity(4).lerp(bx, k_) @ T(0, 0, zc) @ R(0, 0, ang) @ R(0, 7 * (1 - k_), 0)
            c.matrix_local = M; c["hide"] = False; out.append(c)
        for c in C: c["hide"] = c not in out
        return {"front": [P.root]}
    return st, frame

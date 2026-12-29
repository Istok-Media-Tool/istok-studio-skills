"""EXAMPLE 8 - an animal that walks (lib/gait.py + lib/fox.py), vertical 1080x1920: a small felt fox trots in from the left, stops, looks up at the speaker (right, above the frame), tilts its head with one paw up, turns past us and trots out"""
from objs import *
from motion import *
from fox import *
from gait import Gait, rot
FPS = 25
N = 156
SC, PITCH = 88, 13
X0, ROW = -600, 1664                                    # where the body is at t = 0
T_STOP, T_LOOK, T_ACT, T_ACT1, T_GO = 2.1, 1.9, 2.66, 3.6, 3.74
HOME = {"fR": (-.4, -1.2), "fL": (.4, -.8), "hR": (-.46, 2.1), "hL": (.46, 1.6)}
S_ = lambda *p: np.array([(0, y, z) for y, z in p], float)
STAND = S_((1.95, 3.2), (.8, 3.65), (-.7, 3.0), (-1.75, 4.35))
G = .25
Y_IN, Y_OUT = 70., -80.
yaw = lambda t: mix(mix(Y_IN, 62., ramp(t, 1.4, 2.0)), Y_OUT, ramp(t, T_GO, T_GO + 1.05))
V_IN = 6.97
def vel(t):
    if t < 2.5: return V_IN * (1 - ramp(t, T_STOP - .62, T_STOP))
    return mix(2.7, 8., ramp(t, T_GO + .45, T_GO + 1.15)) * ramp(t, T_GO, T_GO + .35)


def build():
    st = Stage(pitch=PITCH, key=(-4, -3.4, 5.6), e=2.75, soft=.4, amb=(.86, .81, .74), amb_e=.38, fill=.28, rim=.8, samples=28, size=(1080, 1920))
    st.ground(-900, 1900, 1505, 2150)
    F = Fox(); g = Gait(vel, yaw, HOME, [(-1., T_STOP), (T_GO, 9.)], N / FPS + .2, C=4., arm=1.9)

    def frame(k):
        t = k / FPS; X, Y, yw, ph = g.at(t); mv = min(1., abs(vel(t)) / 3); S = STAND.copy(); br = math.sin(t * 2.2)
        act = pulse(t, T_ACT, T_ACT1, .26); look = ramp(t, T_LOOK, T_LOOK + .4) * (1 - ramp(t, T_GO - .16, T_GO + .22))
        cyc = TAU * ph; bob = -.075 * mv * math.cos(2 * cyc + .9)
        S[:, 2] += bob * np.array([1, 1, 1, .7]) + .025 * br * (1 - mv) * np.array([.4, 1, 1, .6]); S[3] += np.array([0, -.3, -.42]) * mv * (1 - .4 * look)
        S[:, 2] += .2 - .12 * mv
        S[0, 0] += .07 * mv * math.sin(cyc); S[3, 0] += .05 * mv * math.sin(cyc + .6)
        S[1:, 2] -= .13 * ring(t, T_STOP - .05, 1.9, .2) * np.array([.4, 1, 1])                       # the body settles after the stop
        w = (yaw(t + .14) - yaw(t - .02)) / .16; bend = max(-1, min(1, w / 170)); S[3, 0] += .75 * bend; S[2, 0] += .15 * bend; S[0, 0] += .35 * bend      # the spine follows the turn
        S[3] += np.array([.0, .1, .2]) * look; S[2:, 2] += .05 * act; S[3, 0] += -.12 * act; S[0, 1] += .08 * act
        P, mt = {}, {}
        for n in HOME:
            x, y, li, u, rel = g.foot(n, t); pt = 0. if u is None else 38 * math.sin(math.pi * min(1, u * 1.35)) * (1 - u) - 8 * math.sin(math.pi * u) * u
            P[n] = (x, y, G + (.62 if n[0] == "f" else .5) * li, pt)
            if n[0] == "h": mt[n[1]] = 74 + 15 * max(-1, min(1, rel)) + 10 * li
        if act > 0: P["fR"] = mix(P["fR"], (-.36, -1.8 , 1.42 + .05 * math.sin(t * 7), 62), act)
        ahead = -26 * ramp(t, T_GO - .1, T_GO + .15) * (1 - ramp(t, T_GO + .5, T_GO + 1.1))
        face = mix(yw + 12 * bend + ahead, 78 - 16 * act, look); nod = mix(3 + 2.5 * mv * math.sin(2 * cyc), -21 + 1.2 * br, look) - 3 * act; tilt = -21 * act + 1.5 * mv * math.sin(cyc)
        # the brush: a line that grows from the rump, sways late against the body
        p = np.array(S[0]) + (S[0] - S[1]) / np.linalg.norm(S[0] - S[1]) * -.1; T_ = [p]; M = 24
        wag = pulse(t, T_ACT + .1, T_ACT1 + .25, .3)
        for i in range(M):
            s_ = i / (M - 1); wv = math.sin(cyc - 2.2 * s_) * mv + (1 - mv) * (.5 * math.sin(TAU * .5 * t - 2 * s_) + 1.1 * wag * math.sin(TAU * 1.9 * (t - T_ACT) - 1.8 * s_))
            el = mix(-34 + 62 * ss(s_ * 1.1), -14 + 26 * ss(s_), mv) + 14 * act * s_ + 5 * mv * math.sin(2 * cyc - 2 * s_); az = 13 * wv * (.35 + s_) - 38 * bend * s_
            e_, z_ = math.radians(el), math.radians(az); p = p + TAIL_L / M * np.array([-math.sin(z_) * math.cos(e_), math.cos(z_) * math.cos(e_), math.sin(e_)]); T_.append(p)
        bl = max(kick(t, 2.36, .07, .09), kick(t, 3.2, .07, .09), kick(t, T_GO - .06, .08, .1)); tw = kick(t, 2.44, .06, .1)
        F.pose(S, P, mt, (nod, face - yw, tilt), T_, None, bl if bl > .15 else 0, (tw, 0.), perk=max(look * .6, act))
        bad = {q: round(v, 2) for q, v in F.reach.items() if v > .03}
        if bad: print("REACH", k, bad, flush=True)
        st.place(F.root, X0 + X * SC, ROW - Y * SC * math.sin(math.radians(PITCH)), SC, yw)
        return {"front": [F.root]}
    return st, frame

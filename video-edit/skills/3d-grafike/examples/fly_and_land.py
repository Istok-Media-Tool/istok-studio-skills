"""EXAMPLE 2 - a bird flies in from the side, brakes, lands on a real edge, looks around, takes off."""
import math
from objs import *
from motion import *
FPS = 25
N = 150
SCALE = 105                   # the bird is about 2 units tall: 210 px here (under 150 px nobody sees it)
LAND = (1500, 420)            # the point under its feet: a REAL shelf edge / phone / table in the reference frame
T_LAND, T_OFF = 1.5, 4.4
A, B, C = (2120, 130), (1720, 170), (1515, 310)      # flight in: start, pass, approach


def bez(p, u):
    q = [(1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u), u ** 3]
    return sum(a * b[0] for a, b in zip(q, p)), sum(a * b[1] for a, b in zip(q, p))


def build():
    st = Stage(pitch=8, key=(-3, -4, 6), e=2.4, amb_e=.55, samples=28)
    st.ground(LAND[0] - 400, LAND[0] + 400, LAND[1] - 16, LAND[1] + 12)     # a thin strip: only the shelf edge gets a shadow
    b = Bird(); g = grounded(b)                                             # yellow; other colours: Bird(body, belly, beak, wing=, mask=, breast=)

    def frame(k):
        t = k / FPS; fl = math.sin(TAU * 7.5 * t)                             # 7.5 wing beats per second
        if t < T_LAND:
            u = 1 - (1 - t / T_LAND) ** 1.7; x, y = bez((A, B, C, LAND), u); x2, _ = bez((A, B, C, LAND), min(1, u + .02))
            yaw = -70 + 50 * ramp(t, T_LAND - .5, T_LAND); br = ramp(t, T_LAND - .45, T_LAND)
            b.pose(pitch=12 - 40 * br, roll=8 * (1 - br) * math.sin(t * 5), flap=52 * fl + 8, fold=0, tuck=1 - br)
        elif t < T_OFF:
            x, y = LAND; q = t - T_LAND; yaw = -20 + 45 * ramp(t, 2.4, 2.7) - 60 * ramp(t, 3.3, 3.6)
            b.pose(pitch=-28 * (1 - ramp(q, 0, .28)) + 4 * math.sin(q * 9) * math.exp(-q * 5),       # begins exactly where the flight ended
                    fold=ramp(q, .02, .3), tuck=0, beak=pulse(t, 2.8, 3.2, .1), squash=.12 * math.exp(-q * 9) * math.cos(q * 26), head=8 * math.sin(t * 2.3))
        else:
            q = (t - T_OFF) / 1.3; x, y = LAND[0] + 620 * q * q, LAND[1] - 520 * q ** 1.25; yaw = 60 * ramp(t, T_OFF, T_OFF + .25)
            b.pose(pitch=-24 * ramp(q, 0, .2), flap=55 * fl + 8, fold=1 - ramp(q, 0, .1), tuck=ramp(q, .2, .5))
        st.place(g, x, y, SCALE, yaw, ground=LAND[1])
        return {"front": [g]} if x < 2180 and y > -260 else {}
    return st, frame

"""EXAMPLE 3 - a small world grows BEHIND the person and the table: hills, sun, trees.  Needs a matte and surface_edge in scene.json."""
import math
from objs import *
from motion import *
FPS = 25
N = 150
EDGE = 780                    # row of the table's far edge in the reference frame (same line as surface_edge)
T_OUT = 5.2


def build():
    st = Stage(pitch=9, key=(-3, -4, 6), e=2.6, amb_e=.5, samples=26)
    L, R_ = hills(12.5, 2.6, 3), hills(12.5, 2.7, 8); S, rays = sun()
    TR = [leaftree(5., i, 6, blobs=7, spread=1.8, fz=.7)[0] for i in range(3)]

    def frame(k):
        t = k / FPS; off = ramp(t, T_OUT, T_OUT + .6); vis = []
        def up(t0):return spring(t, t0, .7, 1.1) * (1 - off)                  # 0 = hidden behind the table, 1 = up
        for o, x, t0 in ((L, 250, .05), (R_, 1690, .2)):
            g = up(t0)
            if g > .02:
                st.place(o, x, EDGE + 90 + 260 * (1 - g), 74, 0, ground=EDGE + 90); vis.append(o)
        u = ss((t - .7) / 1.4) * (1 - off)
        if u > .01:
            st.place(S, 1500, EDGE + 160 - 470 * u, 62, 0, ground=EDGE - 40, dy=6); rays.matrix_local = R(0, t * 14, 0); vis.append(S)
        for o, x, y, t0, th in zip(TR, (150, 470, 1820), (EDGE - 30, EDGE - 5, EDGE - 35), (.55, .75, .9), (.05, .05, .2)):
            g = spring(t, t0, .7, 1.1)                                        # grows on the hill, and leaves WITH the hill (never shrinks in the air)
            if g > .02 and off < .98:
                st.place(o, x, y + 260 * (1 - up(th)), 40 * g, 10, ground=EDGE - 10, roll=1.2 * math.sin(t * 1.6 + x), dy=1); vis.append(o)
        return {"back": vis}
    return st, frame

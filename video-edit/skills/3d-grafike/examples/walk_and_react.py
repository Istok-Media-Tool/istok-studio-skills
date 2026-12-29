"""EXAMPLE 1 - a character walks in along the table, stops, reacts to a word, and walks out.
All positions are pixels of the reference frame.  Change the block CHANGE HERE, keep the rest."""
import math
from objs import *            # p3d (materials, shapes, Puppet, Stage), cast (costumes), objs (animals, props)
from motion import *
# ------------------------------------------------ CHANGE HERE
FPS = 25
N = 215                       # frames of the scene
SCALE = 62                    # pixels per puppet unit: an adult is about 7 units tall -> 62 = 430 px
FEET = (1620, 905)            # where it stands: ON the table, clear of the person
FROM, TO = (2010, 915), (2010, 915)   # just off the right edge of a 1920 frame
T_WORD, T_OUT = 3.9, 5.4      # seconds from the start of the scene: the spoken word / leaves
WHO = dict(POSTMAN)           # a costume from cast.py, or your own dict (see reference/library.md)


def build():
    st = Stage(pitch=12, key=(-3, -4, 6), e=2.4, amb_e=.5, samples=28)      # pitch = how far the camera looks down on the table
    st.ground(900, 1920, 830, 1060)                                         # the table between its far (y0) and near (y1) edge
    P = Puppet(WHO, "postman"); d = P.d
    letter = attach(box((.62, .03, .42), mat("#F3E9D2", "paper"), bev=.01), P.root)
    wi = Walk.arriving(d, SCALE, FROM, FEET, T_WORD - .6, speed=1.15); wo = Walk(d, SCALE, FEET, TO, T_OUT, speed=1.15)
    CAM = -14                                                                # looks slightly towards the person on his left

    def frame(k):
        t = k / FPS
        if t < wi.t1:                                                       # walks in
            x, y, yaw, Q = wi.pose(t)
        elif t < T_OUT:                                                     # stands, turns to us, raises the letter ON the word
            x, y = FEET; u = ramp(t, wi.t1, wi.t1 + .5); yaw = mix(wi.yaw, CAM, u); Q = turn_step(d, t, wi.t1, .5, stand(d, t))
            r = pulse(t, T_WORD - .12, T_OUT - .15, .3); rest = hand(d, 1, 1.05, .12, -.02); up = hand(d, 1, 1.0, .55, 1.12 + .02 * math.sin(t * 6))
            Q["hL"] = mix(rest, up, r); Q["head"] = (-4 * r, 8 * r, 4 * r); Q["lean"] = -2 * r
        else:                                                               # turns and leaves
            x, y, yaw, Q = wo.pose(t); u = ramp(t, T_OUT - .02, T_OUT + .4); yaw = mix(CAM, wo.yaw, u)
        P.pose(Q)
        bpy.context.view_layer.update()
        letter.matrix_local = P.faL.matrix_local @ T(0, -.1, -d["FA"] - .42)  # the letter lives in the left hand
        st.place(P.root, x, y, SCALE, yaw)
        return {"front": [P.root]}
    return st, frame

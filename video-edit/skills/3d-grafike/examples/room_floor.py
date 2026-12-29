"""EXAMPLE 6 - on the real floor of a room, through depth, with a camera that looks down: a postman comes out from behind the speaker, walks around the corner of the
desk towards us (he gets bigger, his feet stay on their real spots), stops and lifts his hand.
Shows: Room (the lens solved from the four corners of the desk top), metres instead of guessed pixels, layer "back" = behind the person and whatever the matte covers."""
from objs import *
from motion import *
from room import *
FPS = 25
N = 134
ROOM = Room([(920, 470), (1590, 690), (1440, 1010), (650, 555)], long_m=1.6, height=.74)      # far-left, far-right, near-right, near-left corner of the desk top
TALL = 1.2                                      # metres, a child-size helper
UNIT = TALL / 7.1
A, B = (-1.12, .62), (.06, .30)                 # metres from the floor under the far-right corner: along the desk, towards the wall
PITCH = ROOM.pitch(*B, tall=TALL)
T_WORD = 3.9


def build():
    st = Stage(pitch=PITCH, key=(-4.2, -2.2, 5.2), e=2.9, soft=.3, amb=(.90, .87, .88), amb_e=.44, fill=.35, rim=.8, samples=40)
    st.ground(1200, 2400, 720, 1500)            # past the frame edge: the camera moves
    P = Puppet(POSTMAN, "postman"); d = P.d
    w = ROOM.walk(d, A, B, -.42, UNIT, PITCH, speed=1.15); print("WALK arrives at", round(w.t1, 2), "pitch", round(PITCH), flush=True)

    def frame(k):
        t = k / FPS; X, Y, yaw, Q = w.pose(t, end=-14)
        up = ramp(t, T_WORD - .4, T_WORD); rest = hand(d, -1, 1.15, .1, 0)
        if t > w.t1: Q["hR"] = mix(rest, hand(d, -1, 1.35, .35, 1.25 + .05 * math.sin((t - T_WORD) * 9) * up), up); Q["elbR"] = (-.8, .5, -.5); Q["head"] = (-10 * up, 10, 0)
        P.pose(Q); ROOM.stand(st, P.root, X, Y, UNIT, yaw)
        return {"back": [P.root]}
    return st, frame

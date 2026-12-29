"""EXAMPLE 9 - a vehicle and a parcel, no person (lib/van.py + Room3 in lib/room.py), 1920x1080, a table seen from the side and above: a felt delivery van climbs onto the real table from behind its far edge, stops, the back doors open, a parcel hops out, two honks, it drives off over the same edge. The parcel stays."""
from van import *
from room import Room, Room3
FPS = 25
N = 120
QUAD = [(912.5, 471.6), (1591.3, 681.7), (1442.7, 1000.6), (650.8, 553.8)]
R3 = Room3(Room(QUAD, 1.6, .74), .74)
U = .040                                                        # metres per unit: van 30 cm long, 25 cm high
BASE, HALF, RAD = Van.BASE * U, Van.RW * U, Van.RAD * U
T_STOP, T_DOOR, T_POP, T_SHUT, T_HONK, T_GO = 1.60, 1.64, 2.08, 2.76, 3.12, 3.56
HEAD, REAR = 64., (-.190, -.335)                                # where it stands: rear axle, direction
SLOPE = 1.9


def height(X, Y):                                               # flat table, then a hidden ramp behind the far edge
    d = Y - .0; a = .10
    return 0. if d <= 0 else -SLOPE * (d * d / (2 * a) if d < a else d - a / 2)


R_IN, R_OUT, H_IN = .133, .21, -114
_u = np.arange(-1.9, 1.5, .002)
_in = R_IN * math.radians(HEAD - H_IN); _out = R_OUT * math.radians(92 - HEAD)
_k = np.where((_u < 0) & (_u > -_in), 1 / R_IN, 0.) + np.where((_u >= 0) & (_u < _out), 1 / R_OUT, 0.)
_g = np.exp(-.5 * (np.arange(-40, 41) * .002 / .022) ** 2); _k = np.convolve(_k, _g / _g.sum(), "same")
bend = lambda u: float(np.interp(u, _u, _k))
S_IN, S_OUT = 1.50, .87


def dist(t):
    if t < T_STOP:                                              # fast on the ramp, calm on the table, soft stop
        q = max(0., (T_STOP - t) / T_STOP); return -S_IN * (.72 * q ** 1.75 + .28 * q ** 2.6)
    q = max(0., t - T_GO) / 1.18; return S_OUT * q ** 1.9


def build():
    st = Stage(pitch=28, key=(-1.3, 3.9, 6.0), e=2.6, soft=.3, amb=(.93, .90, .88), amb_e=.62, fill=1.15, rim=.3, samples=40)
    R3.table(st, [QUAD[0], (1598, 683.8), (1449.5, 1003.5), QUAD[3]])
    V = Van(); G = Gift(); D = Drive(REAR, HEAD, bend, dist, -1.85, 1.3, BASE, HALF, RAD, height)
    acc = lambda t: (dist(t + .04) - 2 * dist(t) + dist(t - .04)) / .0016
    M0 = D.at(T_POP + .3)[0]; inside = Vector((0, 1.55 * U, 1.38 * U)); land = Vector((-.318, -.545, 0)); A0 = M0 @ inside
    q0 = M0.to_quaternion(); yaw1 = math.radians(HEAD + 90 - 38)

    def gift(t):
        g = t - T_POP
        if g < .16: return None, ss(g / .10) * .16 if g > 0 else 0., 0.             # ducks before the jump
        u = (g - .16) / .46; h1 = .055
        if u < 1:
            p = A0.lerp(land, u); p.z = A0.z * (1 - u ** 1.6) + 4 * h1 * u * (1 - u); sq = -.10 * math.sin(math.pi * u); w = 26 * math.sin(math.pi * u); a = ss(u) * .8
        else:
            v = (g - .62) / .22; p = land.copy(); z = max(0., 4 * .022 * v * (1 - v)) if v < 1 else 0.; p.z = z; a = .8 + .2 * ss(v)
            sq = .20 * math.exp(-(g - .62) / .05) + (.10 * math.exp(-(v - 1) * .22 / .07) if v >= 1 else 0.); w = 22 * math.cos((g - .62) * 26) * math.exp(-(g - .62) / .22)
        return (p, a), sq, w

    def frame(k):
        t = k / FPS; M, roll, steer = D.at(t); a = max(-6., min(6., acc(t)))
        op = [spring(t, T_DOOR + d, .42, 1.5) * (1 - ramp(t, T_SHUT + d, T_SHUT + d + .24)) * 118 for d in (.05, .0)]
        rec = kick(t, T_POP + .22, .1, .3); hk = [kick(t, T_HONK + d, .07, .09) for d in (.07, .29)]; h = sum(hk)
        sq = .13 * kick(t, T_HONK - .02, .08, .06) - .06 * h + .10 * (kick(t, T_HONK + .17, .04, .05) + kick(t, T_HONK + .39, .04, .12)) + .05 * kick(t, T_SHUT + .27, .04, .12)
        idle = .02 * math.sin(t * 55) * ramp(t, .3, .6)
        V.set(roll, steer, op, bounce=idle - .10 * rec, pitch=-.7 * a * (1 if t < T_STOP + .2 else .8) + 4.5 * ring(t, T_STOP - .02, 2.6, .16) - 3.5 * rec + 3 * hk[0] - 2 * hk[1], lean=-.05 * steer * min(1., abs(dist(t + .02) - dist(t - .02)) / .04 / .4), squash=sq, hop=.55 * h)
        R3.put(st, V.root, M, U)
        g, s2, wob = gift(t); G.set(s2, wob)
        if g is None: Q = M @ T(*inside) @ T(0, 0, (idle) * U)
        else: p, b = g; Q = T(*p) @ Matrix.Rotation(mix(q0.to_euler().z, yaw1, b), 4, "Z")
        R3.put(st, G.root, Q, U)
        return {"front": [V.root, G.root] if k > 1 else []}
    return st, frame

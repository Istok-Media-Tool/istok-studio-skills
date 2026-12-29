"""The real floor of a filmed room, solved from the four corners of ONE real rectangle (a desk top, a door, a rug, a sheet of paper).

    ROOM = Room([(920, 470), (1590, 690), (1440, 1010), (650, 555)], long_m=1.6, height=.74)     # far-left, far-right, near-right, near-left, in reference pixels
    ROOM.px(X, Y)            floor metres -> pixel. Origin = the floor under the far-right corner, X along the far edge (+ = away from far-left), Y = away from the near edge
    ROOM.floor(x, y)         pixel of the floor -> metres (h=.5: the pixel lies half a metre above the floor)
    ROOM.pitch(X, Y)         angle for Stage(pitch=...)
    ROOM.stand(st, root, X, Y, unit, yaw)    puts a figure there with the right size and the lean that a wide lens gives; unit = metres per puppet unit
    ROOM.walk(...)           a walk through depth, see FloorWalk
Check the solution first:  python3 room.py  prints nothing; compare ROOM.px(...) of a thing whose place you know (a chair leg, a stool top with h) with the picture."""
import math
import numpy as np
try:
    from mathutils import Matrix, Vector
except ImportError:                     # outside Blender only the pixel <-> metre part is used
    pass


class Room:
    def __init__(s, quad, long_m, height=0., size=(1920, 1080)):
        a, b, c, d = [np.array([*p, 1.]) for p in quad]; s.cx, s.cy = size[0] / 2, size[1] / 2; X = np.cross
        v1, v2 = X(X(a, b), X(d, c)), X(X(a, d), X(b, c))
        if abs(v1[2]) < 1e-9 or abs(v2[2]) < 1e-9:
            raise ValueError("Room: the rectangle is seen without perspective (parallel edges); use st.place and a guessed pitch")
        v1, v2 = v1 / v1[2], v2 / v2[2]; f2 = -((v1[0] - s.cx) * (v2[0] - s.cx) + (v1[1] - s.cy) * (v2[1] - s.cy))
        if f2 <= 0:
            raise ValueError("Room: these four points cannot be a rectangle; read them again (order far-left, far-right, near-right, near-left)")
        s.f = math.sqrt(f2); n = np.cross(s._r(v1), s._r(v2)); n /= np.linalg.norm(n); s.n = n if n[1] > 0 else -n                       # n points down
        P = [s._r(p) / (s._r(p) @ s.n) for p in (a, b, c, d)]; k = long_m / np.linalg.norm(P[1] - P[0]); s.sides = [round(float(np.linalg.norm(P[i] - P[(i + 1) % 4]) * k), 2) for i in range(4)]
        s.H = k + height; s.O = P[1] * k; e = s.O - P[0] * k; s.ex = e / np.linalg.norm(e); e = s.O - P[2] * k; s.ey = e / np.linalg.norm(e); s.top = height

    def _r(s, p): return np.array([p[0] - s.cx, p[1] - s.cy, s.f])

    def _px(s, P): return float(P[0] / P[2] * s.f + s.cx), float(P[1] / P[2] * s.f + s.cy)

    def _at(s, X, Y, h=0.): return s.O + X * s.ex + Y * s.ey + s.n * (s.top - h)

    def px(s, X, Y, h=0.): return s._px(s._at(X, Y, h))

    def floor(s, x, y, h=0.):
        q = s._r((x, y)); q = q / (q @ s.n) * (s.H - h) - s.O; return round(float(q @ s.ex), 3), round(float(q @ s.ey), 3)

    def pitch(s, X, Y, tall=1.):
        P = s._at(X, Y, tall / 2); return math.degrees(math.asin(P @ s.n / np.linalg.norm(P)))

    def spot(s, X, Y, tall, pitch):
        """-> x, y, frame pixels per metre, lean (metres sideways per metre of height)"""
        x, y = s.px(X, Y); u, v = s.px(X, Y, tall); m = (y - v) / (tall * math.cos(math.radians(pitch))); return x, y, m, (u - x) / (tall * m)

    def stand(s, st, root, X, Y, unit, yaw=0, tall=1.2, lean=.78):
        """lean 1 = exactly what the lens does to vertical lines, a little less reads better"""
        from mathutils import Matrix
        pitch = math.degrees(st.p); x, y, m, sh = s.spot(X, Y, tall, pitch); st.place(root, x, y, m * unit, yaw); a = math.radians(yaw); S = Matrix.Identity(4); S[0][2], S[1][2] = lean * sh * math.cos(a), -lean * sh * math.sin(a)
        root.matrix_world = root.matrix_world @ S; return x, y, m * unit

    def walk(s, d, A, B, t0, unit, pitch, speed=1., carry=()): return FloorWalk(s, d, A, B, t0, unit, pitch, speed, carry)


class FloorWalk:
    """walk on the floor from A to B (metres), also towards / away from the camera: the size changes and every planted foot stays on its real spot.
    w.t1 = arrival; X, Y, yaw, pose = w.pose(t); then ROOM.stand(st, P.root, X, Y, unit, yaw) and P.pose(pose)"""
    def __init__(s, room, d, A, B, t0, unit, pitch, speed, carry):
        from motion import Walk
        s.R, s.d, s.A, s.unit, s.p = room, d, A, unit, pitch; L = math.hypot(B[0] - A[0], B[1] - A[1]); s.D = ((B[0] - A[0]) / L, (B[1] - A[1]) / L)
        s.w = Walk(d, 1., (0, 0), (L / unit, 0), t0, speed=speed, turn=0, carry=carry); s.t0, s.t1 = s.w.t0, s.w.t1

    def pose(s, t, end=None):
        """end = the yaw he turns to when he arrives (None = keeps the direction of the walk)"""
        from motion import stand, turn_step, ramp, mix
        g, _, _, Q = s.w.pose(t); X, Y = s.A[0] + s.D[0] * g * s.unit, s.A[1] + s.D[1] * g * s.unit; sp = math.sin(math.radians(s.p)); x, y, m, _ = s.R.spot(X, Y, 1.2, s.p); sc = m * s.unit
        a, b = s.R.px(X + s.D[0] * .02, Y + s.D[1] * .02); yaw = math.degrees(math.atan2(a - x, (b - y) / sp))
        if end is not None: yaw = mix(yaw, end, ramp(t, s.t1 - .25, s.t1 + .4))
        if t >= s.t1: Q = stand(s.d, t)
        c, z = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        for nm, sd in (("R", -1), ("L", 1)):
            q = list(Q.get("ft" + nm, (sd * s.d["HW"], 0, s.d["SOLE"], 0))); f = -q[1] * s.unit; fx, fy = s.R.px(X + s.D[0] * f, Y + s.D[1] * f); u, v = (fx - x) / sc, -(fy - y) / (sp * sc)
            Q["ft" + nm] = (c * u + z * v + q[0], -z * u + c * v, q[2], q[3])
        if end is not None: Q = turn_step(s.d, t, s.t1 - .25, .65, Q)
        return X, Y, yaw, Q


# ---- rigid things (car, box, robot) in any pose, also tilted, in the air or below the surface
#   s3 = Room3(ROOM, top=.74)      top = height of the table top (0 for the floor): X, Y, z = 0 is then ON it
#   s3.put(st, root, M, unit)      M = 4x4 pose in metres: X along the far edge, Y away from the near edge, z up; unit = metres per model unit
#   s3.table(st, quad)             shadow plane with the true four corners of the table; it also hides everything below and behind it
class Room3:
    def __init__(s, room, top=.74): s.R, s.top = room, top

    def px(s, X, Y, z=0.): return np.array(s.R.px(X, Y, s.top + z))

    def put(s, st, root, M, unit):
        X, Y, Z = M.translation; e = .05; A = st.M; L = A[:2, :2]; c = s.px(X, Y); q = A @ (*c, 1.)
        jx, jy = [L @ (s.px(X + a, Y + b) - s.px(X - a, Y - b)) / (2 * e) for a, b in ((e, 0), (0, e))]; jz = L @ (s.px(X, Y, 2 * e) - c) / (2 * e)
        sp, cp, tp = math.sin(st.p), math.cos(st.p), math.tan(st.p); g = lambda j: (j[0] / 100, -j[1] / 100 / tp, -j[1] / 100)      # pixel step on the surface -> stage
        a, b = g(jx), g(jy); h = -jz[1] / 100 / cp; u = (jz[0] / 100, -h * sp, h * cp)
        W = Matrix(((a[0], b[0], u[0], q[0] / 100), (a[1], b[1], u[1], st.depth(q[1])), (a[2], b[2], u[2], -q[1] / 100), (0, 0, 0, 1)))
        root.matrix_world = W @ Matrix.Translation((0, 0, Z)) @ M.to_3x3().to_4x4() @ Matrix.Scale(unit, 4)
        st.__dict__.setdefault("placed", {})[root.name] = (float(c[0]), float(c[1]), float(h * unit * 100)); st.__dict__.setdefault("floor", {})[root.name] = float(q[1])

    def table(s, st, quad):
        g = st.ground(0, 1, 0, 1); g["quad"] = [float(v) for p in quad for v in p]; return g

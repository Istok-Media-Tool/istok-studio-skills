"""runs inside Blender: renders the layers of a scene file.  Called by render.py, do not call by hand."""
import sys, os, json, math, importlib.util, traceback
LIB = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, LIB)
import bpy, numpy as np
import p3d
from mathutils import Vector
A = json.loads(sys.argv[sys.argv.index("--") + 1])
sys.path.insert(0, os.path.dirname(A["scene"]))
IDENT = [[1, 0, 0], [0, 1, 0]]


Base = p3d.Stage


class TrackedStage(Base):
    """everything is placed in the pixels of the REFERENCE frame; the camera movement is applied here, so renders stay sharp"""
    M = np.array(IDENT, float)

    def _m(s):
        M = s.M
        return M, math.hypot(M[0][0], M[1][0]), math.degrees(math.atan2(M[1][0], M[0][0]))

    def place(s, root, px, py, scale, yaw=0, ground=None, roll=0, dy=0.):
        """root's ground point at pixel (px,py); scale = pixels per puppet unit; yaw 0 to the camera, -90 left, +90 right, 180 back"""
        M, k, r = s._m()
        x, y = M[0][0] * px + M[0][1] * py + M[0][2], M[1][0] * px + M[1][1] * py + M[1][2]
        g = y if ground is None else M[1][0] * px + M[1][1] * ground + M[1][2]
        s.__dict__.setdefault("placed", {})[root.name] = (px, py, scale)
        s.__dict__.setdefault("floor", {})[root.name] = g
        Base.place(s, root, x, y, scale * k / 100, yaw, ground=g, roll=roll, dy=dy, cam=-r)

    def ground(s, x0, x1, y0, y1):
        """real surface between rows y0 (far) and y1 (near): invisible, but catches the shadows"""
        (a, b), (c, d) = [y if isinstance(y, (tuple, list)) else (y, y) for y in (y0, y1)]          # a row, or (row at x0, row at x1) for an edge that is not level
        g = Base.ground(s, x0, x1, min(a, b), max(c, d))
        g["quad"] = [x0, a, x1, b, x1, d, x0, c]
        return g

    def camera(s, M):
        s.M = np.array(M, float)
        for g in s.grounds:
            q = list(g["quad"])
            for v, i in zip(g.data.vertices, range(0, 8, 2)):
                x, y = q[i], q[i + 1]
                X, Y = s.M[0] @ (x, y, 1), s.M[1] @ (x, y, 1)
                v.co = (X / 100, s.depth(Y) + .01, -Y / 100)
            g.data.update()


p3d.Stage = TrackedStage


def bounds(st, roots):
    """frame box of the visible meshes, or None when they are fully outside"""
    lo, hi = np.array([1e9, 1e9]), np.array([-1e9, -1e9])
    for r in roots:
        for o in [r] + list(r.children_recursive):
            if o.type != "MESH" or o.hide_render:
                continue
            for c in o.bound_box:
                v = o.matrix_world @ Vector(c)
                p = np.array([v.x * 100, -v.z * 100])
                lo, hi = np.minimum(lo, p), np.maximum(hi, p)
    if hi[0] < lo[0]:
        return None
    # room for the shadow, also of a figure in the air or just outside the frame: it falls away from the key light, as long as the light is low
    h = hi[1] - lo[1]
    floor = max([st.__dict__.get("floor", {}).get(q.name, hi[1]) for q in roots] + [hi[1]])
    tall = min(floor, st.H * 1.3) - lo[1]
    kx, ky, kz = st.key
    side = min(2.2, abs(kx / max(.3, kz))) * tall + 40
    L, R = (.45 * h + 20, max(.45 * h + 20, side)) if kx < 0 else (max(.45 * h + 20, side), .45 * h + 20)
    low = max(0, ky / max(.3, kz)) * math.sin(st.p) * tall
    b = [int(lo[0] - L), int(lo[1] - 24), int(hi[0] + R), int(max(hi[1], floor if st.grounds else 0) + .22 * h + 16 + low)]
    return None if b[2] < 0 or b[3] < 0 or b[0] > st.W or b[1] > st.H else b


SUNK = {}
LAST, JUMPS = {}, {}


def jumps(st, roots, k):
    """parts (hand, head, book...) that leap from one frame to the next inside their own figure: the eye sees it as a pop"""
    now = {}
    for r in roots:
        I = r.matrix_world.inverted()
        for o in r.children_recursive:
            if o.type == "MESH" and not o.hide_render and not o.get("hide") and not (o.parent and o.parent.get("hide")) and max(o.dimensions) > .25 * r.matrix_world.to_scale().x:
                now[(r.name, o.name)] = (k, (I @ o.matrix_world).translation.copy())
    for q, (_, v) in now.items():
        a, b = LAST.get(q), LAST.get((q, 2))
        if a and b and a[0] == k - 1 and b[0] == k - 2:
            d = (v - a[1]).length - (a[1] - b[1]).length
            if d > .4 and (q[0] not in JUMPS or d > JUMPS[q[0]][0]):
                JUMPS[q[0]] = (d, q[1], k)
    for q, v in now.items():
        LAST[(q, 2)] = LAST.get(q); LAST[q] = v


def sunk(st, roots):
    """names of things that stand on the surface but reach below it (their origin is in the middle)"""
    out = {}
    for r in roots:
        if r.name not in st.__dict__.get("placed", {}) or not st.grounds:
            continue
        I = r.matrix_world.inverted()
        z = min((min((I @ o.matrix_world @ Vector(c)).z for c in o.bound_box) for o in r.children_recursive if o.type == "MESH" and not o.hide_render and o.name != "ground"), default=0.)
        lifted = abs(st.floor[r.name] - (st.M[1][0] * st.placed[r.name][0] + st.M[1][1] * st.placed[r.name][1] + st.M[1][2])) > 2
        if z < -.4 and not lifted:
            out[r.name] = z
    return out


def dump(st, res, f):
    """all visible triangles with colours, for the quick preview drawn by render.py"""
    P, C = [], []
    for name, L in res.items():
        for r in [getattr(o, "root", o) for o in (L or [])]:
            off = {q.name for o in [r] + list(r.children_recursive) if o.get("hide") for q in [o] + list(o.children_recursive)}
            for o in [r] + list(r.children_recursive):
                if o.type != "MESH" or o.name in off or o.hide_render or not len(o.data.polygons):
                    continue
                me = o.data; me.calc_loop_triangles()
                v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); M = np.array(o.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
                t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3); a = me.attributes.get("col")
                if a and a.domain == "POINT":
                    c = np.empty(len(v) * 4, np.float32); a.data.foreach_get("color", c); c = c.reshape(-1, 4)[:, :3][t[:, 0]]
                else:
                    m = me.materials[0] if me.materials else None; c = np.tile(np.array((m.get("base") if m and m.get("base") else (.6, .6, .6)))[:3], (len(t), 1))
                P.append(v[t]); C.append(c)
    np.savez(f, P=np.concatenate(P) if P else np.zeros((0, 3, 3)), C=np.concatenate(C) if C else np.zeros((0, 3)), key=np.array(st.key, float), size=(st.W, st.H))


def main():
    if A.get("preview"):                                   # no wool: only the forms
        init = Base.__init__
        Base.__init__ = lambda s, *a, **k: init(s, *a, **{**k, "fuzz": .001})
    sp = importlib.util.spec_from_file_location("scene", A["scene"])
    S = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(S)
    p3d_stage = S.build()
    st, frame = p3d_stage[0], p3d_stage[1]
    if not isinstance(st, TrackedStage):
        raise RuntimeError("make the stage with p3d.Stage(...) after `import p3d` / `from objs import *`")
    if A.get("spp"):
        st.sc.cycles.samples = A["spp"]
    if A.get("scale", 1) != 1:
        st.sc.render.resolution_percentage = int(100 * A["scale"])
    tr = json.load(open(A["track"]))["M"] if A.get("track") else {}
    roots = [o for o in bpy.context.scene.objects if o.parent is None and o.type not in ("CAMERA", "LIGHT") and not o.is_shadow_catcher]
    n = 0
    far = (0., 0)
    for k in A["frames"]:
        ok = f"{A['out']}/{k:05d}.ok"
        if os.path.exists(ok) and not A.get("force"):
            continue
        if n >= A["max"]:
            print("MORE", flush=True)
            return
        n += 1
        st.camera(tr.get(str(k), IDENT))
        pm = sys.modules.get("p3d")
        if pm:
            pm.REACH[0] = 0.
        res = frame(k) or {}
        if pm and pm.REACH[0] > far[0]:
            far = (pm.REACH[0], k)
        if not isinstance(res, dict):
            res = {"front": res}
        bpy.context.view_layer.update()
        if A.get("preview"):
            dump(st, res, f"{A['out']}/{k:05d}.npz")
            continue
        if A.get("check"):
            L = [getattr(o, "root", o) for v in res.values() for o in (v or [])]
            jumps(st, L, k)
            if k % A.get("say", 1) and k != A["frames"][-1]:
                continue
            print("CHECK", k, {a: len(v or []) for a, v in res.items()}, "box", bounds(st, L) if L else None,
                  "feet", {a: tuple(round(float(x)) for x in v) for a, v in st.__dict__.get("placed", {}).items()}, flush=True)
            for a, z in sunk(st, L).items():
                if a not in SUNK:
                    SUNK[a] = z
                    print(f"NOTE  '{a}' reaches {-z:.1f} units below the surface at frame {k}: use grounded(...) if it must stand there (fine for hills, sun, things behind an edge)", flush=True)
            continue
        made = {}
        for name, L in res.items():
            shadow = not name.endswith("_noshadow")
            L = [getattr(o, "root", o) for o in (L or [])]
            if not L:
                continue
            for r in roots:
                st.show(r, False)
            for r in L:
                st.show(r, True)
            hid = [q for r in L for o in [r] + list(r.children_recursive) if o.get("hide") for q in [o] + list(o.children_recursive)]      # a hidden part hides its wool too
            for o in hid:
                o.hide_render = True
            for g in st.grounds:
                g.hide_render = not shadow
            b = bounds(st, L)
            if b is None:
                continue
            f = f"{A['out']}/{k:05d}_{name}.png"
            st.shot(f, tuple(b))
            made[name] = b
        json.dump(dict(box=made, placed={a: [round(float(v), 2) for v in b] for a, b in st.__dict__.get("placed", {}).items()}), open(ok, "w"))
    for a, (d, o, k) in JUMPS.items():
        print(f"NOTE  '{o}' of '{a}' leaps {d:.1f} units in one frame at {k} (fine for a take-off or a hit). Otherwise blend into the new pose over 6-10 frames (mix + ramp), a hand first travels, then grabs", flush=True)
    if A.get("check") and far[0] > .15:
        print(f"NOTE  a hand or foot is {far[0]:.2f} units too far for its limb at frame {far[1]} (fine in a leap through the air): a planted foot then floats or slides, a hand misses its prop. Bring the target closer, lower the body or step nearer", flush=True)
    if A.get("check"):
        print("LOOK ", p3d.LOOK["surface"], "| colours in this scene:", " ".join(sorted(p3d.USED)), flush=True)
        un = [c for c in p3d.LOOK["colors"] if c not in p3d.USED]
        if un:
            print("NOTE  colours of the look that this scene does not use:", " ".join(un), flush=True)
    print("DONE", flush=True)


try:
    main()
except Exception:
    traceback.print_exc()
    print("SCENE_ERROR", flush=True)
    sys.exit(1)

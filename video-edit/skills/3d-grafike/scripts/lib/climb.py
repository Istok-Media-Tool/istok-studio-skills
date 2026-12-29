"""Ladder, climbing, hammer, thumb, sign with 3D letters, relay of hand targets.  from climb import *  (after objs, motion, more)"""
import math, os
from objs import *
from motion import *
from more import *
from mathutils import Matrix, Vector


def text3d(s, m, width=None, height=None, font=None, depth=.06, bev=.014):
    """solid letters, face -Y, centred on the origin, scaled to `width` or `height` (units). A real mesh, so --preview, boxes and hiding work"""
    cu = bpy.data.curves.new("txt", "FONT"); cu.body = s; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.size = 1
    for f in (font, "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf", "/System/Library/Fonts/Supplemental/Arial Black.ttf", r"C:\Windows\Fonts\ariblk.ttf"):
        if f and os.path.exists(f):
            cu.font = bpy.data.fonts.load(f); break
    o = bpy.data.objects.new("txt", cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
    k = width / o.dimensions.x if width else height / o.dimensions.y
    cu.extrude = depth / 2 / k; cu.bevel_depth = bev / k; cu.bevel_resolution = 2; cu.resolution_u = 8; bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    o = bpy.data.objects.new("letters", me); bpy.context.scene.collection.objects.link(o); me.materials.clear(); me.materials.append(m)
    v = np.array([q.co for q in me.vertices]); c = (v.max(0) + v.min(0)) / 2; me.transform(R(90, 0, 0) @ Matrix.Scale(k, 4) @ T(*-c)); return o


class Ladder:
    """origin = middle between the feet, up +Z, rungs along X. RS = height of every rung along the ladder"""
    def __init__(s, n=7, gap=.95, hw=.62, r=.07, col="#C08A4E"):
        s.root = empty("ladder"); s.n, s.gap, s.hw, s.r, s.L = n, gap, hw, r, gap * n + .5; w, w2 = mat(col, "wood"), mat("#D9AE73", "wood")
        for sd in (-1, 1): attach(lump(box((.13, .19, s.L), w, (sd * hw, 0, s.L / 2), bev=.04), .012, 2), s.root)
        for i in range(1, n + 1):
            o = loft([(-hw - .09, r * .9, r * .9), (0, r, r), (hw + .09, r * .9, r * .9)], w2, "rung", 20, 2); o.data.transform(T(0, 0, gap * i) @ R(0, 90, 0)); attach(o, s.root)
    def rung(s, M, i, x=0.):
        return M @ Vector((x, 0, s.gap * i))
    def rail(s, M, sd, h):
        return M @ Vector((sd * s.hw, 0, h))


def climber(L, M, y0, sole, x=.25, up=2, hw=.38):
    """key poses of climbing `up` rungs: at(v) v 0..up+1 -> feet {R L}: (X, Y, Z, pitch), hands {R L}: (point, grip 0..1), height u 0..up of the hips.  y0 = where he stands in front of the ladder"""
    n = up + 1; foot = {"R": [0], "L": [0]}; hand_ = {"R": [5], "L": [5]}
    for j in range(n):                                      # one foot and the opposite hand move together
        a, b = ("R", "L") if j % 2 == 0 else ("L", "R"); foot[a].append(min(up, j + 1)); foot[b].append(foot[b][-1]); hand_[b].append(6 + j // 2); hand_[a].append(hand_[a][-1])
    sx = dict(R=1, L=-1)                                    # he faces the ladder (yaw 180): his right hand is on +X
    def fp(q, i):
        if i == 0: return Vector((sx[q] * x, y0, sole))
        p = L.rung(M, i, sx[q] * x); return p + Vector((0, -.2, L.r + sole))
    def at(v):
        v = min(n, max(0., v)); j = min(n - 1, int(v)); u = v - j; F, H = {}, {}
        for q in "RL":
            a, b = foot[q][j], foot[q][j + 1]; A, B = fp(q, a), fp(q, b)
            if a == b: F[q] = (*A, 0.)
            else:
                e = ss(min(1, u / .8)); zz = ss(min(1, u / .62)); s_ = math.sin(math.pi * min(1, u / .8)); F[q] = (A.x + (B.x - A.x) * e, A.y + (B.y - A.y) * e - .55 * s_, A.z + (B.z - A.z) * zz + .16 * s_, 14 * s_)
            a, b = hand_[q][j], hand_[q][j + 1]; A, B = L.rung(M, a, sx[q] * hw), L.rung(M, b, sx[q] * hw)
            if a == b: H[q] = (A, True)
            else:
                e = ss(min(1, max(0, (u - .12) / .6))); s_ = math.sin(math.pi * e); H[q] = (A.lerp(B, e) + Vector((0, -.32 * s_, 0)), e in (0., 1.))
        k = min(foot["R"][j], foot["L"][j]) * 1.; c = [0, .1] + [i - .95 if i < n else up for i in range(2, n + 1)]
        return F, H, c[j] + (c[j + 1] - c[j]) * ss(u)
    at.n = n
    return at


def hammer():
    """origin = grip, handle along -Y, striking face -Z at HEAD"""
    r = empty("hammer"); attach(lump(tube([(0, .3, 0), (0, -.2, .0), (0, -.95, 0)], [.075, .06, .055], mat("#B4773F", "wood")), .008, 3), r)
    g = mat("#6C7178", "metal"); o = loft([(-.3, .12, .12), (-.2, .13, .13), (-.14, .085, .085), (.05, .1, .1), (.2, .07, .06), (.36, .11, .02)], g, "hh", 24, 4); attach(o, r, T(0, -.95, 0)); return r
HEAD = Vector((0, -.95, -.3))


def aim(p, h, s):
    """hammer matrix: grip at p, handle towards h, striking direction s"""
    y = -Vector(h).normalized(); z = -Vector(s); z = (z - y * z.dot(y)).normalized(); x = y.cross(z); return Matrix(((x.x, y.x, z.x, p[0]), (x.y, y.y, z.y, p[1]), (x.z, y.z, z.z, p[2]), (0, 0, 0, 1)))


def mixm(A, B, u):
    if u <= 0: return A.copy()
    if u >= 1: return B.copy()
    a, b = A.decompose(), B.decompose(); return Matrix.LocRotScale(a[0].lerp(b[0], u), a[1].slerp(b[1], u), a[2].lerp(b[2], u))


def thumb(m, r=.25):
    """fist with the thumb up: origin = wrist side of the fist, thumb +Z, curled fingers look to -Y"""
    L = [ball((r * .8, r * .95, r * .95), None, (0, 0, 0))]
    for k in range(4): L.append(ball((r * .62, r * .36, r * .27), None, (0, -r * .72, r * (.62 - .42 * k)), (0, 0, 0)))
    L.append(capsule(r * 1.05, r * .33, r * .37, None)); L[-1].data.transform(T(r * .1, -r * .1, r * .5) @ R(180, 0, 0)); L[-1].data.materials.clear()
    return sculpt(L, m, .022, 3, "thumb")


class Relay:
    """one hand through many jobs: add(t0, t1, fn) = from t0 to t1 it travels from the old target to fn(t), then stays with fn. fn -> Vector; arc = detour vector in the middle"""
    def __init__(s, fn): s.K = [(-9, -8, fn, None)]
    def add(s, t0, t1, fn, arc=None): s.K.append((t0, t1, fn, arc)); return s
    def at(s, t):
        i = max(j for j, k in enumerate(s.K) if k[0] <= t); a, b, f, arc = s.K[i]; u = ramp(t, a, b); p = Vector(f(t))
        if u < 1: p = Vector(s.K[i - 1][2](t)).lerp(p, u) + (Vector(arc) * math.sin(math.pi * u) if arc else Vector((0, 0, 0)))
        return p


def seg_gap(a, b, c, d):
    """smallest distance between two straight pieces a-b and c-d: minus both radii < 0 means they go through each other"""
    a, b, c, d = map(Vector, (a, b, c, d)); P = [a.lerp(b, i / 16) for i in range(17)]; e = d - c; best = 9.
    for p in P: u = max(0, min(1, (p - c).dot(e) / max(1e-9, e.dot(e)))); best = min(best, (p - c - e * u).length)
    return best

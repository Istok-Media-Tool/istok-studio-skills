"""soft animals: any pattern painted on felt, and body parts that bend along a curve.   from soft import *"""
import bpy, math, numpy as np
from objs import *
from p3d import LOOK, recol, _obj, _getco, _setco, ik3, set_bone
from mathutils import Matrix, Vector
sm = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))      # soft step 0..1 between a and b


# ---------------------------------------------------------------- helper 1: paint any pattern on felt (mesh + its wool)
def painted(name="painted"):
    """felt whose colour comes from the point attribute 'col'; its noise sticks to 'rest', so it does not swim when the mesh bends"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); I = b.inputs
    c = N.new('ShaderNodeAttribute'); c.attribute_name = "col"; r = N.new('ShaderNodeAttribute'); r.attribute_name = "rest"
    def noise(sc, det, ro):
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = ro
        L.new(r.outputs['Vector'], n.inputs['Vector']); return n.outputs[0]
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .25; mr.inputs['From Max'].default_value = .75; mr.inputs['To Min'].default_value = .74; mr.inputs['To Max'].default_value = 1.2
    L.new(noise(5, 5, .65), mr.inputs[0]); v = N.new('ShaderNodeVectorMath'); v.operation = 'SCALE'; L.new(c.outputs['Color'], v.inputs[0]); L.new(mr.outputs[0], v.inputs['Scale'])
    L.new(v.outputs[0], I['Base Color']); I['Roughness'].default_value = .95; I['Specular IOR Level'].default_value = .05; I['Sheen Weight'].default_value = .3; I['Sheen Roughness'].default_value = .5
    bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .5; bu.inputs['Distance'].default_value = .035; L.new(noise(18, 6, .7), bu.inputs['Height']); L.new(bu.outputs[0], I['Normal'])
    q = {"clay": (.52, .35, .2), "vinyl": (.3, .5, .02), "paper": (.85, .1, .1), "wood": (.5, .35, .15), "watercolor": (.95, .04, .3)}.get(LOOK["surface"])      # the look of the brand: no wool
    if LOOK["surface"] == "watercolor": mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = .74, 1.24
    elif q: mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = .93, 1.06
    if q: I['Roughness'].default_value, I['Specular IOR Level'].default_value, bu.inputs['Strength'].default_value = q; I['Sheen Weight'].default_value = 0.
    return m


def paint(o, fn):
    """fn(points Nx3 in the object's own coordinates) -> weights [(hex, w 0..1), ...] laid over each other; also for the wool object of fuzz()"""
    P = _getco(o); col = np.zeros((len(P), 3))
    for h, w in fn(P):
        w = np.broadcast_to(np.asarray(w, float), len(P))[:, None]; col = col * (1 - w) + np.array(lin(hexc(recol(h)))) * w
    a = o.data.attributes.new("col", 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[col, np.ones(len(P))].astype(np.float32).ravel())
    a = o.data.attributes.new("rest", 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', P.astype(np.float32).ravel())


# ---------------------------------------------------------------- helper 2: soft body part that follows a curve every frame
class Bend:
    """a form modelled along +Z (0..L) that bends with a curve: body, tail, neck, snake, trunk, arm. set(points) = the centre line, any number"""
    def __init__(s, o, L, wool=None):
        s.o = [q for q in (o, wool) if q]; s.L = L; s.rest = [_getco(q) for q in s.o]
    def set(s, C, wide=None):
        C = np.asarray(C, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; k = np.linspace(0, d[-1], 60)
        C = np.c_[[np.interp(k, d, C[:, i]) for i in range(3)]].T; Tn = np.gradient(C, axis=0); Tn /= np.linalg.norm(Tn, axis=1, keepdims=True)
        X = np.zeros_like(Tn); x = np.array([1., 0, 0])
        for i, t in enumerate(Tn):                                # the frame is carried along the curve, so it never flips
            x = x - t * x.dot(t); x /= np.linalg.norm(x); X[i] = x
        Y = np.cross(Tn, X); u = np.linspace(0, s.L, 60); f = d[-1] / s.L
        for q, V in zip(s.o, s.rest):
            z = np.clip(V[:, 2], 0, s.L); I = lambda A: np.stack([np.interp(z, u, A[:, i]) for i in range(3)], 1); t = I(Tn)
            w = 1 if wide is None else wide(z / s.L)[:, None]
            _setco(q, (I(C) + I(X) * V[:, :1] * w + I(Y) * V[:, 1:2] * w + t * (V[:, 2:] - z[:, None]) * f).astype(np.float32))


def bez(P, n=40):
    u = np.linspace(0, 1, n)[:, None]; P = np.asarray(P, float); return (1 - u) ** 3 * P[0] + 3 * u * (1 - u) ** 2 * P[1] + 3 * u * u * (1 - u) * P[2] + u ** 3 * P[3]

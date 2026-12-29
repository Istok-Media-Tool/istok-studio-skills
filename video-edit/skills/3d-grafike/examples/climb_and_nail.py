"""EXAMPLE 10 - climbing and working (lib/climb.py), real 3D letters, a board that rises behind the table, 1920x1080. The handyman: ladder in, against the board, two rungs up, nails the crooked sign, down, thumb, out."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from climb import *
FPS = 25
N = 212
HOLD = (146, 158)             # frames 147..158 repeat frame 146 (he holds the pose): copied, not rendered
SCALE = 58
X0, Y0 = 112, 893             # the middle of the ladder's foot line on the table
YAW = 8
STAND = .95                   # his line on the table (units towards the camera are minus)
YB = 3.62                     # face of the board
T_IN, T_LEAN = 1.42, 1.95
T_UP, T_TOP = 2.15, 3.02
HITS = (3.68, 3.95, 4.22)
T_DN, T_FLOOR = 4.48, 5.12
T_THUMB, T_BACK = 5.5, 6.15
T_OUT = 6.42
T_SINK = 7.54
tm = lambda k: (min(k, HOLD[0]) + max(0, k - HOLD[1])) / FPS
MAN = dict(skin="#E0AE88", nose="#CF8A6C", hair="#5A3A28", mustache=1, top="#C4693F", cuff="#D98A5C", leg="#3F6488", shoe="#6A4329", hat=basecap("#E0B04A"),
           extra=lambda s: overalls(s, "#3F6488"), dims=dict(AD, HR=.68))
AUDIT = []


def grain(col, way="Z", sc=.75): return mat(col, "wood", var=.14, sss=0., across=way, grain=sc)


def fine(o, n=14):
    import bmesh
    b = bmesh.new(); b.from_mesh(o.data)
    for ax, c in ((Vector((1, 0, 0)), n),):
        xs = [v.co.x for v in b.verts]; a, e = min(xs), max(xs)
        for i in range(1, c): bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=Vector((a + (e - a) * i / c, 0, 0)), plane_no=ax)
    b.to_mesh(o.data); b.free(); return o



def build():
    st = Stage(pitch=12, key=(-3.6, -4, 5.4), e=2.5, soft=.4, amb_e=.5, samples=28)
    st.ground(-700, 1500, (859.5, 839.5), 1079)      # the real far edge is not level
    W = empty("world"); P = Puppet(MAN, "man"); P.root.parent = W; d = P.d; skin = mat(MAN["skin"], "clay")
    base = d["L1"] + d["L2"] + d["SOLE"]
    # ---------------- board
    B = attach(empty("board"), W); wd = [grain(c) for c in ("#94663A", "#87592F", "#9E7043")]; post = grain("#7E532C", "X", 1.); BX0, BX1, BZ0, BZ1 = -1.0, 8.45, 5.0, 10.35; n = 5; h = (BZ1 - BZ0) / n
    for i in range(n): attach(fine(lump(box((BX1 - BX0, .2, h - .04), wd[i % 3], ((BX0 + BX1) / 2, .1, BZ0 + h * (i + .5)), bev=.04), .012, 1.3, i)), B)
    for x in (BX0 + 1.0, BX1 - 1.0): attach(lump(box((.42, .3, 13.), post, (x, .36, 4.0), bev=.05), .012, 1.3), B)
    # ---------------- sign, hangs on its right nail
    SW_, SH, SX, SZ = 6.85, 1.75, 4.72, 8.6; S = attach(empty("sign"), W)
    PV = Vector((SW_ / 2 - .32, 0, SH / 2 - .3)); NL = Vector((-SW_ / 2 + .34, 0, SH / 2 - .32))
    attach(fine(lump(box((SW_, .16, SH), mat("#F3E6C8", "clay", sss=0., rough=.7), bev=.06), .008, 1.5)), S)
    attach(text3d("3 SAVETA", mat("#A5341F", "clay", sss=0., rough=.55), width=SW_ - 1.15), S, T(0, -.1, -.1))
    nm = mat("#8D9299", "metal")
    def nail():
        e = empty("nail"); o = loft([(0, .035, .035), (.44, .035, .035), (.44, .11, .11), (.5, .1, .1)], nm, "nl", 16, 2); o.data.transform(R(90, 0, 0)); attach(o, e); return e
    n1, n2 = attach(nail(), S), attach(nail(), S); n1.matrix_local = T(PV.x, .34, PV.z)
    # ---------------- ladder, hammer, hands
    L = Ladder(gap=.85, hw=1.05); attach(L.root, W); LEAN = math.asin((YB - .12 - 1.95) / (L.L - .15)); M1 = T(0, 1.95, .02) @ R(-math.degrees(LEAN), 0, 0)
    H = hammer(); attach(H, W); FH = attach(fist(skin), H)
    FR = {q: attach(fist(skin), W) for q in "RL"}; TH = attach(thumb(skin), W)
    clm = climber(L, M1, STAND, d["SOLE"], x=.32, hw=.93); climb = lambda t: clm.n * (ramp(t, T_UP, T_TOP) * .5 + .5 * min(1, max(0, (t - T_UP) / (T_TOP - T_UP)))) if t < T_DN else clm.n * (1 - (ramp(t, T_DN, T_FLOOR) * .5 + .5 * min(1, max(0, (t - T_DN) / (T_FLOOR - T_DN)))))
    # ---------------- walks (units, not pixels: scale 1)
    wi = Walk.arriving(d, 1, (-4.6, 0), (0, 0), T_IN + .3, speed=1.3, turn=18, carry="RL") if 0 else Walk(d, 1, (-5.6, 0), (0, 0), 0, speed=1.3, turn=18, carry="RL"); wi.t0 = T_IN - wi.T; wi.t1 = T_IN
    wo = Walk(d, 1, (0, 0), (-7.5, 0), T_OUT, speed=1.3, turn=18, carry="RL"); print("WALK in", round(wi.t0, 2), wi.t1, "out", wo.t0, round(wo.t1, 2), flush=True)
    AWAY, CAM = 180., 20.

    def carried(X, bob, far):
        """ladder on the far shoulder; far = the side of the body it is on does not matter, it is always behind him"""
        phi = 68; A = R(0, -phi, 0); G = A @ Vector((L.hw, 0, 1.6 if far > 0 else 2.6)); C = Vector((X + far * .95, STAND + 1.4, 4.72 + bob)); return T(*(C - G)) @ A

    def ladder(t):
        if t < T_LEAN + .01:
            x = wi.pose(t)[0]; A = carried(x, .03 * math.sin(t * 13), 1); u = ramp(t, T_IN - .12, T_LEAN)
        else:
            x = wo.pose(t)[0]; A = carried(x, .03 * math.sin(t * 13) * ramp(t, T_OUT, T_OUT + .4), -1); u = 1 - ramp(t, T_BACK + .22, T_OUT + .3)
        return mixm(A, M1, u), u

    def body(t):
        """X, yaw, pose dict"""
        if t < wi.t1:
            X, _, yaw, Q = wi.pose(t)
        elif t < T_OUT:
            X, Q = 0., stand(d, t); yaw = wi.yaw
            yaw = mix(yaw, AWAY, ramp(t, T_LEAN - .28, T_UP)); Q = turn_step(d, t, T_LEAN - .28, T_UP - T_LEAN + .28, Q)
            if t > T_FLOOR - .05: a, b = T_FLOOR - .05, T_THUMB; yaw = mix(AWAY, CAM, ramp(t, a, b)); Q = turn_step(d, t, a, b - a, Q)
            if t > T_BACK - .05: yaw = mix(CAM, wo.yaw, ramp(t, T_BACK - .05, T_OUT)); Q = turn_step(d, t, T_BACK - .05, T_OUT - T_BACK + .05, Q)
        else:
            X, _, yaw, Q = wo.pose(t)
        return X, yaw, Q

    def frame(k):
        t = tm(k); st.place(W, X0, Y0, SCALE, YAW)
        up = spring(t, .45, .85, .7) * (1 - ramp(t, T_SINK, T_SINK + .4)); drop = -12.4 * (1 - up); B.matrix_local = T(0, YB, drop)
        LM, lu = ladder(t); L.root.matrix_local = LM
        # sign: crooked, lifted level with the left hand, trembles after every hit
        SAG = 8.5; lift = ramp(t, 3.2, 3.52); a = SAG * (1 - lift) + 1.6 * ring(t, 1.05, 1.6, .45) * (1 - lift) + sum(.7 * ring(t, h, 9, .1) for h in HITS)
        SM = T(SX, YB - .1, SZ + drop) @ T(*PV) @ R(0, -a, 0) @ T(*-PV); S.matrix_local = SM; deep = sum(ramp(t, h - .02, h + .01) for h in HITS) / 3; n2.matrix_local = T(NL.x, .12 + .22 * deep, NL.z)
        X, yaw, Q = body(t); RM = T(X, STAND, 0) @ R(0, 0, yaw); RI = RM.inverted()
        # ---------- climbing: feet and hips in world axes
        v = climb(t); on = T_UP - .02 <= t <= T_FLOOR; CF, CH, hu = clm(v); cl = ramp(v, 0, 1.2); work = pulse(t, 3.0, 4.52, .32)
        if on:
            for q in "RL": x, y, z, p = CF[q]; w = RI @ Vector((x, y, z)); Q["ft" + q] = (w.x, w.y, w.z, p)
            hz = base + .02 - .1 * cl * (1 - ramp(v, 2, 3)) + hu * L.gap * math.cos(LEAN); Q["hip"] = (-(.26 * cl + hu * L.gap * math.sin(LEAN)), hz); Q["lean"] = 12 * ramp(t, T_LEAN - .1, T_UP + .1) * (1 - ramp(t, T_FLOOR - .2, T_FLOOR + .05)) - 5 * cl; Q["hx"] = -.25 * work; Q["twist"] = -46 * work; Q["sway"] = 0
            for q, sd in (("R", -1), ("L", 1)): Q["knee" + q] = (sd * (.12 + 1.05 * ramp(v, 0, .2)), -1, 0)
            Q["head"] = (-14 * cl * (1 - work) - 2 * work, -30 * work, 0)
        if T_IN < t < T_UP: Q["head"] = (-6, 0, 0); Q["lean"] = 12 * ramp(t, T_LEAN - .1, T_UP + .1)
        BM = RM @ T(Q.get("hx", 0), *Q["hip"]) @ R(Q.get("lean", 0), Q.get("sway", 0), Q.get("twist", 0))
        # ---------- hammer: belt -> hand -> hits -> belt
        belt = BM @ T(-.42, d["D"] + .3, .08) @ R(-90, 0, 0) @ R(0, 0, 0)
        nw = SM @ Vector((NL.x, .12 + .22 * deep - .5, NL.z)); s1, h1 = Vector((0, 1, 0)), Vector((.6, 0, .8)); s0, h0 = Vector((.55, .6, .5)), Vector((-.5, -.62, .6))
        hit = aim((0, 0, 0), h1, s1); hit = T(*(nw - hit @ HEAD)) @ hit; bk = aim((hit.translation.x + .12, hit.translation.y - .75, hit.translation.z - .05), h0, s0)
        u = 0.
        for j, h in enumerate(HITS): u = max(u, ramp(t, h - .07, h) * (1 - ramp(t, h + .02, h + .15)) if t < h or j < 2 else 1 - ramp(t, h + .06, h + .2))
        swing = mixm(bk, hit, u); GR, PUT = 3.22, 4.62
        HM = mixm(mixm(belt, swing, ramp(t, GR, GR + .3)), belt, ramp(t, PUT - .26, PUT)); w_ = math.sin(math.pi * ramp(t, GR, GR + .3)) + math.sin(math.pi * ramp(t, PUT - .26, PUT)); HM = T(.45 * w_, -.4 * w_, 0) @ HM; H.matrix_local = HM; inhand = GR <= t <= PUT; FH["hide"] = not inhand
        # ---------- hands
        ph = Q.get("ftR", (0, 0))[1] / (.6 * wi.S) if not on else 0; mv = 1 if t < wi.t1 - .3 or t > T_OUT + .3 else 0
        rest = lambda sd: lambda t: RM @ Vector(hand(d, sd, 1.22, .1 - .22 * sd * ph * mv, .0))
        rail = lambda sd, a, b, t0, t1: lambda t: L.rail(LM, sd, mix(a, b, ramp(t, t0, t1)))
        rung = lambda q: lambda t: CH[q][0]
        spot = lambda t: SM @ Vector((-SW_ / 2, 0, -.42))
        thp = lambda t: RM @ Vector(hand(d, 1, 1.75, .3, .93 + .03 * kick(t, 5.72, .1, .1) + .03 * kick(t, 5.95, .1, .1)))
        RH = Relay(rest(-1)).add(T_LEAN - .12, T_UP + .02, rung("R"), (.3, -.3, 0)).add(3.02, GR, lambda t: belt.translation, (.2, -.2, 0)).add(GR, GR + .01, lambda t: HM.translation).add(PUT, PUT + .16, rung("R"), (.2, -.2, 0)).add(T_FLOOR - .14, T_FLOOR + .1, rest(-1), (0, -.3, 0)).add(T_BACK + .05, T_BACK + .28, rail(1, 3.6, 2.6, T_BACK + .28, T_OUT + .2))
        LH = Relay(rail(1, 1.6, 4.0, T_IN - .1, T_LEAN)).add(T_LEAN - .1, T_LEAN, rest(1)).add(T_LEAN + .02, T_UP + .04, rung("L"), (0, -.2, 0)).add(3.02, 3.2, spot, (0, -.3, 0)).add(4.3, 4.48, rung("L"), (0, -.3, 0)).add(T_FLOOR - .1, T_THUMB, thp, (0, -.4, 0)).add(T_BACK - .1, T_OUT, rest(1), (0, -.1, 0))
        jobs = {"R": (RH, [(T_UP + .02, 3.02), (PUT + .16, T_FLOOR - .14), (T_BACK + .28, 99)]), "L": (LH, [(-9, T_LEAN - .1), (T_UP + .04, 3.02), (3.2, 4.3), (4.48, T_FLOOR - .1)])}
        shR = lambda sd: BM @ Vector((sd * d["SW"] * .93, 0, d["T"] - .3))
        for q, sd in (("R", -1), ("L", 1)):
            rl, G = jobs[q]; p = rl.at(t); grip = any(a <= t <= b for a, b in G) and (not on or not (T_UP < t < T_FLOOR) or not (t < 3.02 or t > 4.6) or CH[q][1])
            F_ = FR[q]; F_["hide"] = not grip
            if grip:
                if q == "L" and 3.2 <= t <= 4.3: F_.matrix_local = T(*p) @ SM.to_3x3().to_4x4() @ R(90, 0, 0)
                elif on or T_LEAN < t < T_BACK: F_.matrix_local = T(*p) @ R(0, 0, 90)
                else: F_.matrix_local = T(*p) @ LM.to_3x3().to_4x4() @ R(90, 0, 0)
            isth = q == "L" and T_THUMB - .12 < t < T_BACK - .02
            if q == "L": TH["hide"] = not isth
            tight = grip or (q == "R" and inhand) or isth; (P.handR if q == "R" else P.handL)["hide"] = tight
            w = p + (shR(sd) - p).normalized() * (.14 if tight else 0.) + (Vector((0, 0, -.16)) if isth else Vector()); r = RI @ w; Q["h" + q] = tuple(r)
            if isth: dr = (Vector((2.9, YB, 8.4)) - p).normalized(); TH.matrix_local = T(*p) @ aim((0, 0, 0), (-.25, 1, 0), -dr)
        if t > T_UP + .1 and t < T_FLOOR: Q["elbR"] = (-.3 - .5 * work, .5, -.9); Q["elbL"] = (.3 + .4 * work, .5, -.9)
        if T_FLOOR < t < T_OUT: th = pulse(t, T_THUMB - .1, T_BACK + .05, .22); Q["elbL"] = (.6, .35, -.8); Q["head"] = (-15 * th, -14 * th, 7 * th); Q["sway"] = -2 * th
        if t < T_LEAN: Q["elbL"] = (-.2, .3, -1)
        if t > T_BACK + .2: Q["elbR"] = (.2, .3, -1)
        P.pose(Q); P.root.matrix_local = RM; audit(t, P, Q, BM, RM, LM, L, d)
        return {"back": [W]}

    def audit(t, P, Q, BM, RM, LM, L, d):
        """arms, legs, head against rails and rungs: how deep do they cut into each other (hands and feet excepted)"""
        bpy.context.view_layer.update(); W0 = lambda o, z: RM @ (o.matrix_local @ Vector((0, 0, z))); SG = [(L.rail(LM, s, 0), L.rail(LM, s, L.L), .1) for s in (-1, 1)] + [(L.rung(LM, i, -.6), L.rung(LM, i, .6), L.r) for i in range(1, L.n + 1)]
        for n, l, r, e in (("ua", d["UA"], d["AW"], 0), ("fa", d["FA"], d["AW"] * .9, .3), ("th", d["L1"], d["LW"], 0), ("sh", d["L2"], d["LW"] * .86, .35)):
            for q in "RL":
                o = getattr(P, n + q); a, b = W0(o, 0), W0(o, -(l - e)); gap = min(seg_gap(a, b, c, e_) - r - z for c, e_, z in SG)
                if gap < -.03: AUDIT.append((round(t, 2), n + q, round(gap, 2)))
                y = max(a.y, b.y) + r - YB
                if y > 0 and max(a.z, b.z) > 4.3: AUDIT.append((round(t, 2), n + q + " board", round(-y, 2)))
        for nm_, sd in (("R", -1), ("L", 1)):
            s_ = BM @ Vector((sd * d["SW"] * .93, 0, d["T"] - .3)); q_ = RM @ Vector(Q["h" + nm_]); x_ = (q_ - s_).length - d["UA"] - d["FA"]
            if x_ > .03: AUDIT.append((round(t, 2), "REACH hand " + nm_, -round(x_, 2)))
            s_ = BM @ Vector((sd * d["HW"], 0, 0)); f_ = Q.get("ft" + nm_, (sd * d["HW"], 0, d["SOLE"], 0)); x_ = (RM @ Vector((f_[0], f_[1], f_[2] + .12)) - s_).length - d["L1"] - d["L2"]
            if x_ > .03: AUDIT.append((round(t, 2), "REACH foot " + nm_, -round(x_, 2)))
        hc = BM @ T(0, 0, d["T"] + d["NK"] + .68); g = min(seg_gap(hc.translation, hc.translation, c, e_) - .72 - z for c, e_, z in SG)
        if g < 0: AUDIT.append((round(t, 2), "head", round(g, 2)))
        if t > (N - 1 - 12) / FPS - .001 and AUDIT:
            D = {}
            for a, b, c in AUDIT: D.setdefault(b, []).append((a, c))
            for b, l in D.items(): print("NOTE  through:", b, "worst", min(l, key=lambda q: q[1]), "from", l[0][0], "to", l[-1][0], "in", len(l), "frames", flush=True)
            AUDIT.clear()
    return st, frame

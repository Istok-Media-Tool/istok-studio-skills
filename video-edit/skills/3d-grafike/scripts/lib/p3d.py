"""p3d - real 3D felt-and-clay puppets for Blender (runs inside blender -b -P).
Units: 1 BU = 100 puppet units. Character space: forward = -Y, up = +Z, the character's left = +X, ground z = 0."""
import bpy,math,numpy as np
from mathutils import Matrix,Vector,Euler
TAU=2*math.pi
hexc=lambda h:tuple(int(h.lstrip('#')[i:i+2],16)/255 for i in(0,2,4))
lin=lambda c:tuple(x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c)
_M={};RNG=np.random.default_rng(7);FUZZ=[1.0]
# ------------------------------------------------------------------ the brand's look
SURFACES={"felt":{},"clay":{"felt":"clay","cloth":"clay"},"vinyl":{k:"vinyl" for k in("felt","cloth","clay")},"paper":{k:"paper" for k in("felt","cloth","clay")},"wood":{"felt":"wood","cloth":"wood"},"watercolor":{k:"paint" for k in("felt","cloth","clay","wood","paper")}}
LOOK={"surface":"felt","colors":{}};USED={}
def look(src=None,surface=None,colors=None):
    """the look of a brand for everything in the scene, at the top of scene.py: look("look.json") or look(surface="vinyl", colors={"#library colour": "#brand colour"})"""
    d={}
    if src:
        import sys,os,json
        f=src if os.path.isabs(src) else os.path.join(os.path.dirname(os.path.abspath(sys._getframe(1).f_globals.get("__file__","."))),src);d=json.load(open(f,encoding="utf-8"))
    LOOK["surface"]=surface or d.get("surface","felt")
    if LOOK["surface"] not in SURFACES:raise ValueError(f"surface {LOOK['surface']!r}: one of {', '.join(SURFACES)}")
    LOOK["colors"]={a.upper():b for a,b in {**d.get("colors",{}),**(colors or {})}.items()};_M.clear();return d
def recol(h):
    """library colour -> brand colour"""
    USED[h.upper()]=USED.get(h.upper(),0)+1;return LOOK["colors"].get(h.upper(),h)
# ------------------------------------------------------------------ materials
def mat(col,kind="felt",name=None,**k):
    """felt | clay | cloth | metal | gloss | glass | paper | glow | wood | vinyl | paint (watercolour)"""
    col=recol(col);k0=kind;kind=SURFACES[LOOK["surface"]].get(kind,kind)
    if "stripe" in k:k["stripe"]=(recol(k["stripe"][0]),k["stripe"][1])
    if k0!=kind:k={a:b for a,b in k.items() if a not in("rough","var","bump")};k.update(sss=0.) if kind=="clay" else None
    key=(col,kind,tuple(sorted(k.items())))
    if key in _M:return _M[key]
    m=bpy.data.materials.new(name or f"{kind}_{col}");m.use_nodes=True;nt=m.node_tree;N=nt.nodes;L=nt.links
    b=next(n for n in N if n.type=='BSDF_PRINCIPLED');c=lin(hexc(col));I=b.inputs
    if kind=="glow":
        b.inputs['Base Color'].default_value=(*c,1);I['Emission Color'].default_value=(*c,1);I['Emission Strength'].default_value=k.get("e",2.);_M[key]=m;return m
    tc=N.new('ShaderNodeTexCoord');src=tc.outputs['Object']
    def noise(sc,det=4,rough=.6):
        n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=det;n.inputs['Roughness'].default_value=rough;L.new(src,n.inputs['Vector']);return n.outputs[0]
    S={"felt":(9,.95,.05,26,.55,.035),"cloth":(6,.9,.1,40,.35,.02),"clay":(3.2,.52,.35,9,.22,.02),"wood":(3,.5,.35,14,.18,.02),"paper":(4,.85,.1,30,.1,.01),"metal":(3,.32,.5,8,.08,.01),"gloss":(3,.12,.6,8,.03,.005),"glass":(3,.05,.8,8,.02,.004),"vinyl":(3,.3,.5,8,.03,.004),"paint":(1.5,.95,.04,38,.45,.02)}[kind]
    amt=k.get("var",.16 if kind in("felt","cloth") else (.07 if k0=="clay" else .15) if kind=="paint" else .03 if kind=="vinyl" else .045 if kind=="wood" and k0!=kind else .09)
    mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[6].default_value=(*[x*(1-amt*1.6) for x in c],1);mx.inputs[7].default_value=(*[min(1,x*(1+amt*1.5)+.004) for x in c],1)
    if kind=="wood":
        w=N.new('ShaderNodeTexWave');w.inputs['Scale'].default_value=2.2;w.inputs['Distortion'].default_value=5;w.inputs['Detail'].default_value=3
        if k.get("across"):w.bands_direction=k["across"];w.inputs['Scale'].default_value=k.get("grain",.75);w.inputs['Distortion'].default_value=7      # across = the axis across the grain: 'Z' for a plank that lies along X
        L.new(src,w.inputs['Vector']);L.new(w.outputs[1],mx.inputs[0])
    elif kind=="paint":                                                     # blooms: light and dark pools of pigment with soft borders
        mr=N.new('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP';mr.inputs['From Min'].default_value=.3;mr.inputs['From Max'].default_value=.7;L.new(noise(S[0],3,.5),mr.inputs[0]);L.new(mr.outputs[0],mx.inputs[0])
    else:L.new(noise(S[0]),mx.inputs[0])
    out=mx.outputs[2]
    if "stripe" in k:                                                       # (colour, period): horizontal knit stripes
        c2,per=k["stripe"];sx=N.new('ShaderNodeSeparateXYZ');L.new(src,sx.inputs[0]);ma=N.new('ShaderNodeMath');ma.operation='MULTIPLY';ma.inputs[1].default_value=1/per;L.new(sx.outputs[2],ma.inputs[0])
        fr=N.new('ShaderNodeMath');fr.operation='FRACT';L.new(ma.outputs[0],fr.inputs[0]);gt=N.new('ShaderNodeMath');gt.operation='GREATER_THAN';gt.inputs[1].default_value=.55;L.new(fr.outputs[0],gt.inputs[0])
        m2=N.new('ShaderNodeMix');m2.data_type='RGBA';L.new(gt.outputs[0],m2.inputs[0]);L.new(out,m2.inputs[6]);m2.inputs[7].default_value=(*lin(hexc(c2)),1);out=m2.outputs[2]
    if kind=="paint":                                                      # pigment pools towards the edge of the form
        lw=N.new('ShaderNodeLayerWeight');lw.inputs['Blend'].default_value=.5;pw=N.new('ShaderNodeMath');pw.operation='POWER';pw.inputs[1].default_value=2.2;L.new(lw.outputs['Facing'],pw.inputs[0])
        m3=N.new('ShaderNodeMix');m3.data_type='RGBA';L.new(pw.outputs[0],m3.inputs[0]);L.new(out,m3.inputs[6]);m3.inputs[7].default_value=(*[x*.42 for x in c],1);out=m3.outputs[2]
    L.new(out,I['Base Color']);I['Roughness'].default_value=k.get("rough",S[1]);I['Specular IOR Level'].default_value=S[2]
    bu=N.new('ShaderNodeBump');bu.inputs['Strength'].default_value=S[4];bu.inputs['Distance'].default_value=S[5]*k.get("bump",1);L.new(noise(S[3],6,.7),bu.inputs['Height']);L.new(bu.outputs[0],I['Normal'])
    if kind=="clay":I['Subsurface Weight'].default_value=k.get("sss",.14);I['Subsurface Radius'].default_value=(.12,.05,.03);I['Subsurface Scale'].default_value=.35
    if kind in("felt","cloth"):I['Sheen Weight'].default_value=.35;I['Sheen Roughness'].default_value=.5
    if kind=="metal":I['Metallic'].default_value=.85
    if kind=="vinyl":I['Coat Weight'].default_value=.35;I['Coat Roughness'].default_value=.18
    if kind=="glass":I['Coat Weight'].default_value=.8
    m["base"]=c;_M[key]=m;return m
# ------------------------------------------------------------------ meshes
def _obj(name,V,F,m,smooth=True):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(v) for v in V],[],F);me.update();o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o)
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if m:me.materials.append(m)
    return o
def loft(rings,m,name="loft",seg=40,sub=6,p=2.,cap=True):
    """rings: [(z,rx,ry[,cx,cy])] bottom->top, smoothly interpolated; p = superellipse power (2 ellipse, 3 boxier)"""
    R=np.array([(list(r)+[0,0])[:5] for r in rings],float);n=len(R);t=np.arange(n);tt=np.linspace(0,n-1,(n-1)*sub+1)
    d=np.zeros_like(R);d[1:-1]=(R[2:]-R[:-2])/2;d[0]=R[1]-R[0];d[-1]=R[-1]-R[-2];Q=[]
    for x in tt:
        i=min(n-2,int(x));u=x-i;h=(2*u**3-3*u**2+1,u**3-2*u**2+u,-2*u**3+3*u**2,u**3-u**2);Q.append(h[0]*R[i]+h[1]*d[i]+h[2]*R[i+1]+h[3]*d[i+1])
    V=[];F=[]
    for z,rx,ry,cx,cy in Q:
        for k in range(seg):
            a=TAU*k/seg;c,s=math.cos(a),math.sin(a);V.append((cx+max(rx,.002)*math.copysign(abs(c)**(2/p),c),cy+max(ry,.002)*math.copysign(abs(s)**(2/p),s),z))
    for j in range(len(Q)-1):
        for k in range(seg):a,b=j*seg+k,j*seg+(k+1)%seg;F.append((a,b,b+seg,a+seg))
    if cap:F.append(tuple(range(seg))[::-1]);F.append(tuple((len(Q)-1)*seg+k for k in range(seg)))
    return _obj(name,V,F,m)
def capsule(L,r0,r1,m,name="cap",flat=1.):
    """hangs from the origin down to z=-L, round ends"""
    R=[(-L-r1*math.cos(a),r1*math.sin(a),r1*math.sin(a)*flat) for a in np.linspace(.05,math.pi/2,5)]+[(-L*.5,(r0+r1)/2,(r0+r1)/2*flat)]+[(r0*math.sin(a),r0*math.cos(a),r0*math.cos(a)*flat) for a in np.linspace(0,math.pi/2-.05,5)]
    return loft(R,m,name,32,4)
def ball(r,m,loc=(0,0,0),rot=(0,0,0),name="ball",seg=40):
    r=(r,r,r) if isinstance(r,(int,float)) else r;bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=1);o=bpy.context.object;o.name=name
    o.data.transform(Matrix.LocRotScale(Vector(loc),Euler(rot),Vector(r)));o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
    if m:o.data.materials.append(m)
    return o
def box(s,m,loc=(0,0,0),rot=(0,0,0),bev=.03,name="box"):
    bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.name=name;o.data.transform(Matrix.LocRotScale(None,None,Vector(s)))
    d=o.modifiers.new('b','BEVEL');d.width=min(bev,min(s)*.45);d.segments=4;ap(o);o.data.transform(Matrix.LocRotScale(Vector(loc),Euler(rot),None));o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
    if m:o.data.materials.append(m)
    return o
def ap(o):
    bpy.context.view_layer.objects.active=o
    for x in list(o.modifiers):
        with bpy.context.temp_override(object=o,active_object=o,selected_objects=[o]):bpy.ops.object.modifier_apply(modifier=x.name)
def tube(P,r,m,name="tube",res=10,taper=None):
    """round wire through points; r scalar or list"""
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=1;cu.bevel_resolution=res;cu.use_fill_caps=True;s=cu.splines.new('NURBS' if len(P)>2 else 'POLY');s.points.add(len(P)-1)
    rr=r if isinstance(r,(list,tuple)) else [r]*len(P)
    for q,a,b in zip(s.points,P,rr):q.co=(*a,1);q.radius=b
    if len(P)>2:s.order_u=min(4,len(P));s.use_endpoint_u=True;s.resolution_u=10
    o=bpy.data.objects.new(name,cu);bpy.context.scene.collection.objects.link(o);dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o)
    o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.materials.clear();me.materials.append(m);return o
def plate(poly,th,m,name="plate",bev=.02,axis='y'):
    """extruded 2D outline in x-z, thickness th along y"""
    n=len(poly);V=[(x,-th/2,z) for x,z in poly]+[(x,th/2,z) for x,z in poly];F=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    o=_obj(name,V,F,m);bpy.context.view_layer.objects.active=o
    with bpy.context.temp_override(object=o,active_object=o,selected_objects=[o],edit_object=None):
        import bmesh;b=bmesh.new();b.from_mesh(o.data);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(o.data);b.free()
    d=o.modifiers.new('b','BEVEL');d.width=min(bev,th*.45);d.segments=3;d.limit_method='ANGLE';d.angle_limit=.6;ap(o);return o
def join(L,name="part"):
    L=[o for o in L if o];
    if len(L)>1:
        with bpy.context.temp_override(active_object=L[0],object=L[0],selected_objects=L,selected_editable_objects=L):bpy.ops.object.join()
    L[0].name=name;return L[0]
def sculpt(L,m,voxel=.03,smooth=6,name="sculpt"):
    """melt overlapping primitives into one soft clay form"""
    o=join(L,name);o.data.materials.clear();d=o.modifiers.new('r','REMESH');d.mode='VOXEL';d.voxel_size=voxel;d.use_smooth_shade=True;d=o.modifiers.new('s','SMOOTH');d.factor=.5;d.iterations=smooth;ap(o)
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));o.data.materials.append(m);return o
def lump(o,amt=.02,sc=2.,seed=0):
    """hand-made unevenness"""
    t=bpy.data.textures.new('l','CLOUDS');t.noise_scale=1/sc;e=bpy.data.objects.new('le',None);e.location=(seed*3.1,seed*1.7,0);d=o.modifiers.new('d','DISPLACE');d.texture=t;d.strength=amt;d.mid_level=.5;d.texture_coords='LOCAL';ap(o);return o
fuzz_last=[None]
def _getco(o):
    d=o.data;c=d.vertices if o.type=='MESH' else d.attributes['position'].data;k='co' if o.type=='MESH' else 'vector';a=np.empty(len(c)*3,np.float32);c.foreach_get(k,a);return a.reshape(-1,3).copy()
def _setco(o,a):
    d=o.data;(d.vertices if o.type=='MESH' else d.attributes['position'].data).foreach_set('co' if o.type=='MESH' else 'vector',a.ravel());d.update() if o.type=='MESH' else d.update_tag()
def fuzz(o,dens=900,L=.05,r=.0022,mats=None,lay=.6,seed=0,clump=0,curl=.35):
    """wool fibres standing on the surface (a Curves object parented to o)"""
    if LOOK["surface"]!="felt":dens*=.001;r=0.                             # other materials have no wool
    dens*=FUZZ[0];me=o.data;me.calc_loop_triangles();n=len(me.loop_triangles);v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);t=np.empty(n*3,np.int32);me.loop_triangles.foreach_get('vertices',t);t=t.reshape(-1,3)
    A,B,C=v[t[:,0]],v[t[:,1]],v[t[:,2]];cr=np.cross(B-A,C-A);ar=np.linalg.norm(cr,axis=1)/2;N=max(1,int(ar.sum()*dens));g=np.random.default_rng(seed+11);i=g.choice(n,N,p=ar/ar.sum());u=g.random((N,2));f=u.sum(1)>1;u[f]=1-u[f]
    p=A[i]+(B-A)[i]*u[:,:1]+(C-A)[i]*u[:,1:];nn=cr[i]/(np.linalg.norm(cr[i],axis=1,keepdims=True)+1e-9);d=nn+g.normal(0,lay,(N,3));d/=np.linalg.norm(d,axis=1,keepdims=True)
    l=L*g.uniform(.45,1.25,(N,1));k=4;P=np.zeros((N,k,3),np.float32);bend=g.normal(0,curl,(N,3))
    for j in range(k):s=j/(k-1);P[:,j]=p-nn*.004+d*l*s+bend*l*s*s
    cu=bpy.data.hair_curves.new(o.name+"_fz");cu.add_curves([k]*N);cu.attributes['position'].data.foreach_set('vector',P.ravel()) if 'position' in cu.attributes else cu.points.foreach_set('position',P.ravel())
    a=cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT');a.data.foreach_set('value',np.tile(np.array([1,.9,.7,.25],np.float32)*r,N))
    q=bpy.data.objects.new(o.name+"_fz",cu);bpy.context.scene.collection.objects.link(q);q.parent=o;cu.materials.append(mats or (o.data.materials[0] if o.data.materials else None));fuzz_last[0]=q;return q
def empty(name="e",parent=None):
    e=bpy.data.objects.new(name,None);bpy.context.scene.collection.objects.link(e);e.parent=parent;return e
def attach(o,p,M=None):
    o.parent=p
    if M is not None:o.matrix_local=M
    return o
T=lambda x=0,y=0,z=0:Matrix.Translation((x,y,z))
R=lambda x=0,y=0,z=0:Euler((math.radians(x),math.radians(y),math.radians(z)),'XYZ').to_matrix().to_4x4()
# ------------------------------------------------------------------ humanoid
class Puppet:
    """cfg: see COST in cast.py. pose(dict) sets every joint; everything hangs on self.root (ground point, facing -Y)."""
    def __init__(s,c,name="p"):
        g=c.get;s.c=c;d=s.d=dict(L1=1.55,L2=1.5,T=2.35,NK=.12,HR=.62,UA=1.08,FA=1.0,LW=.33,AW=.24,SW=.72,HW=.26,SOLE=.16,D=.42);d.update(g("dims",{}));s.root=empty(name)
        sk=mat(g("skin","#E3B48F"),"clay");tm=mat(g("top","#7A86A0"),g("topk","felt"),**g("topkw",{}));am=mat(g("arm",g("top","#7A86A0")),g("topk","felt"),**g("armkw",g("topkw",{})));lm=mat(g("leg","#5D6B85"),g("legk","felt"));sm=mat(g("shoe","#41332B"),"clay",sss=0.,rough=.55)
        fz=g("fuzz",1.);s.fz=fz
        def F(o,k=1.15,L=.034,**kw):
            if fz and k:fuzz(o,900*k*fz,L,**kw)
            return o
        s.F=F;s.body=empty("body",s.root)                                     # origin = hip centre
        w,dp,t=d["SW"],d["D"],d["T"];belly=g("belly",0.)
        long=g("robe",0.)                                                     # skirt length below the hip
        rr=[(t+.05,w*.34,dp*.5),(t-.04,w*.62,dp*.72),(t-.22,w*.93,dp*.92),(t*.62,w*.92+belly*.3,dp*1.02+belly*.6),(t*.34,w*.8+belly*.5,dp*1.0+belly),(t*.1,w*.86+belly*.4,dp*1.03+belly*.7),(-.22,w*.9+belly*.3,dp*1.08+belly*.5),(-.34,w*.8+belly*.2,dp*.95+belly*.4)]
        s.skirt=None
        if long:
            fl=g("flare",1.12);s.sk0=dp*1.12;s.skl=long;sr=[(-long-.02,w*fl*1.08,dp*1.45),(-long+.03,w*fl*1.12,dp*1.5),(-long*.5,w*fl*1.0,dp*1.3),(-.12,w*.93,dp*1.14),(.25,w*.9,dp*1.08)]
            s.skirt=lump(loft(sr,tm,"skirt",56,7,2.2),.03,1.6,3);s.skirt.parent=s.body
        s.torso=lump(loft(rr[::-1],tm,"torso",48,6,2.35),.035,1.6,1);s.torso.parent=s.body;F(s.torso)
        if not s.skirt:                                                       # the seat of the trousers: covers the round bottom of the shirt
            pv=[(z,rx*1.035+.012,ry*1.035+.012) for z,rx,ry in((-.40,w*.62+belly*.2,dp*.78+belly*.3),(-.33,w*.84+belly*.2,dp*.99+belly*.4),(-.2,w*.915+belly*.3,dp*1.09+belly*.5),(-.02,w*.89+belly*.35,dp*1.07+belly*.6),(.05,w*.86+belly*.35,dp*1.04+belly*.6))]
            s.seat=lump(loft(pv,lm,"seat",48,5,2.35),.02,1.6,1);s.seat.parent=s.body;F(s.seat)
        if s.skirt:q=F(s.skirt);s.skz=fuzz_last[0] if fuzz_last and fz else None;s.skm=[_getco(s.skirt),_getco(s.skz) if s.skz else None]
        s.neck=attach(loft([(-.15,.2,.2),(.05,.17,.17),(d["NK"]+.28,.17,.17)],sk,"neck",24),s.body,T(0,0,t))
        s.head=empty("head",s.body);s.head.location=(0,0,t+d["NK"]);s._head(sk)
        for sd,nm in((-1,"R"),(1,"L")):
            r=g("aw",d["AW"]);a=attach(lump(capsule(d["UA"],r*1.12,r*.95,am,"ua"),.02,2,2+sd),s.root);F(a);b=attach(lump(capsule(d["FA"]-.1,r*.96,r*.88,am if not g("bare") else sk,"fa"),.02,2,4+sd),s.root)
            if not g("bare"):F(b)
            h=s._hand(sd,mat(g("glove"),"felt") if g("glove") else sk);h.parent=b;h.matrix_local=T(0,0,-d["FA"]-.02)
            if not g("bare"):cu=attach(loft([(-.07,r*1.02,r*1.02),(0,r*1.06,r*1.06),(.09,r*1.02,r*1.02)],mat(g("cuff",g("arm",g("top","#7A86A0"))),"felt"),"cuff",28,3),b,T(0,0,-d["FA"]+.12))
            q=d["LW"];barel=g("bareleg");lu=tm if (barel=="all" and long) else sk if barel=="all" else lm;ll=sk if barel else lm
            th=attach(lump(capsule(d["L1"],q*1.12,q*.96,lu,"thigh"),.02,2,6+sd),s.root);sh=attach(lump(capsule(d["L2"]-.05,q*.96*(.8 if barel else 1),q*(.62 if barel else .86),ll,"shin"),.02,2,8+sd),s.root)
            if barel!="all":F(th)
            if not barel:F(sh)
            if g("shorts"):attach(F(loft([(-d["L1"]*.72,q*1.32,q*1.32),(-d["L1"]*.3,q*1.28,q*1.28),(.1,q*1.2,q*1.2)],lm,"short",32)),th)
            fo=attach(sculpt([ball((q*.82,q*1.35,q*.56),None,(0,-q*.55,q*.12)),ball((q*.72,q*.8,q*.7),None,(0,q*.1,q*.3))],sm,.035,5,"shoe"),s.root)
            so=attach(loft([(-.035,q*.56,q*1.02),(-.01,q*.64,q*1.12),(.05,q*.68,q*1.16)],mat("#2A211C","clay",sss=0.),"sole",32,3),fo,T(0,-q*.46,-q*.38));setattr(s,"ua"+nm,a);setattr(s,"fa"+nm,b);setattr(s,"hand"+nm,h);setattr(s,"th"+nm,th);setattr(s,"sh"+nm,sh);setattr(s,"ft"+nm,fo)
        if g("extra"):g("extra")(s)
    def _hand(s,sd,m):
        r=s.d["AW"]*.92;L=[ball((r*.8,r*.5,r*.95),None,(0,0,-r*.75))]
        for k in range(4):
            x=(k-1.5)*r*.4;L.append(ball((r*.24,r*.26,r*.62),None,(x,-r*.12,-r*1.6+abs(k-1.4)*r*.12),(.35,0,0)))
        L.append(ball((r*.25,r*.27,r*.55),None,(-sd*r*.82,-r*.3,-r*.85),(.3,sd*.55,0)));return sculpt(L,m,.026,4,"hand")
    def _head(s,sk):
        c=s.c;g=c.get;r=s.d["HR"];z=r*.98;hd=s.head;A=lambda o,M=None:attach(o,hd,M)
        if g("helmet"):
            A(lump(ball((r*1.12,r*1.1,r*1.15),mat("#E9E2D2","clay",sss=.05),(0,0,z)),.02,1.5));A(ball((r*.84,r*.62,r*.72),mat("#1E3A5E","glass"),(0,-r*.62,z)));bpy.ops.mesh.primitive_torus_add(major_radius=r*.86,minor_radius=r*.09,major_segments=48);o=bpy.context.object;o.data.materials.append(mat("#B9B2A4","clay",sss=0.));o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));o.data.transform(Matrix.LocRotScale(Vector((0,-r*.72,z)),Euler((math.pi/2,0,0)),Vector((1,1,.9))));A(o)
            for sd in(-1,1):A(ball((r*.14,r*.26,r*.26),mat("#B9B2A4","clay",sss=0.),(sd*r*1.1,0,z)))
            return
        L=[ball((r*.9,r*.9,r),None,(0,0,z)),ball((r*.72,r*.62,r*.56),None,(0,-r*.2,z-r*.45)),ball((r*.3,r*.14,r*.22),None,(-r*.42,-r*.68,z-r*.32)),ball((r*.3,r*.14,r*.22),None,(r*.42,-r*.68,z-r*.32))]
        for sd in(-1,1):L.append(ball((r*.13,r*.2,r*.27),None,(sd*r*.93,r*.04,z-r*.08),(0,0,sd*.35)))
        A(sculpt(L,sk,.035,5,"skull"));A(ball((r*.19,r*.2,r*.17),mat(g("nose",g("skin","#E3B48F")),"clay",sss=.2),(0,-r*.95,z-r*.14)))
        for sd in(-1,1):
            A(ball(r*.092,mat("#15110F","gloss"),(sd*r*.34,-r*.855,z+r*.12)));A(ball((r*.17,r*.05,r*.13),mat("#D98C74","clay",sss=.2),(sd*r*.52,-r*.76,z-r*.24),(0,0,sd*.6)))
            if g("brow",1):A(tube([(sd*r*.18,-r*.9,z+r*.33),(sd*r*.34,-r*.9,z+r*.39),(sd*r*.5,-r*.8,z+r*.33)],r*.045,mat(g("hair","#4A3527"),"felt")))
        if g("smile",1) and not g("mustache"):A(tube([(-r*.2,-r*.83,z-r*.46),(0,-r*.865,z-r*.53),(r*.2,-r*.83,z-r*.46)],r*.024,mat("#7A4538","clay")))
        hm=mat(g("hair","#4A3527"),"felt");h=g("hairstyle","short");fz=lambda o,k=1.6,l=.055,**kw:s.F(o,k,l,r=.0028,**kw)
        if g("mustache"):A(fz(sculpt([ball((r*.3,r*.13,r*.12),None,(sd*r*.22,-r*.87,z-r*.38),(0,sd*.35,sd*-.3)) for sd in(-1,1)]+[ball((r*.14,r*.09,r*.08),None,(sd*r*.48,-r*.76,z-r*.42),(0,sd*.2,0)) for sd in(-1,1)],hm,.022,3),1.,.035))
        cap=lambda k=1.03,cut=.15,back=.1:_cut(ball((r*k,r*k,r*k*1.05),hm,(0,r*back,z+r*.05)),(0,-r*.55,z+r*cut),r)
        if h=="short":A(fz(lump(cap(),.05,3)))
        if h=="bald":A(fz(sculpt([ball((r*.2,r*.42,r*.34),None,(sd*r*.86,r*.25,z+r*.0)) for sd in(-1,1)]+[ball((r*.8,r*.25,r*.36),None,(0,r*.78,z-r*.05))],hm,.035,4)))
        if h=="bun":A(fz(lump(cap(),.04,3)));A(fz(lump(ball((r*.42,r*.42,r*.4),hm,(0,r*.45,z+r*1.12)),.05,4)))
        if h=="long":A(fz(lump(cap(1.05),.04,3)));A(fz(lump(ball((r*.85,r*.4,r*1.0),hm,(0,r*.62,z-r*.45)),.06,3)))
        if h=="curly":
            g2=np.random.default_rng(3);L=[]
            for k in range(46):
                a=g2.uniform(0,TAU);e=g2.uniform(-.75,1.3);v=np.array([math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)])
                if v[1]<-.42 and v[2]<.62:continue
                L.append(ball(r*g2.uniform(.26,.4),None,(v[0]*r*1.08,v[1]*r*1.02+r*.12,z+v[2]*r*1.1)))
            A(fz(sculpt(L,hm,.045,2),1.4,.05))
        if g("hat"):g("hat")(s,r,z,A)
        if g("glasses"):
            for sd in(-1,1):
                bpy.ops.mesh.primitive_torus_add(major_radius=r*.23,minor_radius=r*.028,major_segments=32);o=bpy.context.object;o.data.transform(Matrix.LocRotScale(Vector((sd*r*.34,-r*.95,z+r*.1)),Euler((math.pi/2,0,sd*.2)),None));o.data.materials.append(mat("#3A322C","metal"));A(o)
            A(tube([(-r*.12,-r*.98,z+r*.12),(r*.12,-r*.98,z+r*.12)],r*.025,mat("#3A322C","metal")))
    # -------------------------------------------------------------- pose
    def pose(s,P):
        """P: hip (y,z) or None; lean (deg forward); twist; sway; feet {R,L}:(x,y,z,pitch); hands {R,L}: ('swing',deg) | (x,y,z) in root space; head (pitch,yaw,roll); lift; roll of hands 'hrot'"""
        d=s.d;rest=d["L1"]+d["L2"]+d["SOLE"];hy,hz=P.get("hip",(0,rest-.03));B=T(P.get("hx",0),hy,hz)@R(P.get("lean",0),P.get("sway",0),P.get("twist",0));s.body.matrix_local=B
        hp,hyw,hr=(list(P.get("head",(0,0,0)))+[0,0,0])[:3];s.head.matrix_local=T(0,0,d["T"]+d["NK"])@R(hp,hr,hyw)
        w=d["HW"];LG=[]
        for nm,sd in(("R",-1),("L",1)):
            fx,fy,fz,fp=(list(P.get("ft"+nm,(sd*w,0,d["SOLE"],0)))+[0])[:4];H=B@Vector((sd*w,0,0));ank=Vector((fx,fy,fz+.12));K,E=ik3(H,ank,d["L1"],d["L2"],P.get("knee"+nm,(sd*.12,-1,0)));set_bone(getattr(s,"th"+nm),H,K,(0,-1,0));set_bone(getattr(s,"sh"+nm),K,E,(0,-1,0));getattr(s,"ft"+nm).matrix_local=T(*E)@T(0,0,-.12)@R(fp,0,P.get("toe",8)*sd)
            LG.append((H.copy(),K.copy(),E.copy()))
            S=B@Vector((sd*(d["SW"]*.93),0,d["T"]-.3));h=P.get("h"+nm,("swing",0));L=d["UA"]+d["FA"]
            if isinstance(h[0],str):
                a=math.radians(h[1]);fl=P.get("flex",.12)+max(0,h[1])*.006;up=B.to_3x3()@Vector((sd*.16,-math.sin(a),-math.cos(a)));up.normalize();Eb=S+up*d["UA"];a2=a+fl*1.6;lo=B.to_3x3()@Vector((sd*.04,-math.sin(a2),-math.cos(a2)));lo.normalize();W=Eb+lo*d["FA"]
            else:Eb,W=ik3(S,Vector(h[:3]),d["UA"],d["FA"],P.get("elb"+nm,(sd*.55,.7,-.6)))
            set_bone(getattr(s,"ua"+nm),S,Eb,(0,-1,0));set_bone(getattr(s,"fa"+nm),Eb,W,P.get("palm"+nm,(0,-1,0)))
            if "hrot"+nm in P:getattr(s,"hand"+nm).matrix_local=T(0,0,-d["FA"]-.02)@R(*P["hrot"+nm])
            else:getattr(s,"hand"+nm).matrix_local=T(0,0,-d["FA"]-.02)
        if s.skirt:                                                           # the cloth follows the knees
            Bi=B.inverted();zs=np.linspace(-s.skl-.05,.3,16);lo=[];hi=[];q=d["LW"]*1.05
            for z in zs:
                ys=[]
                for leg in LG:
                    L=[Bi@v for v in leg]
                    for u,v in((L[0],L[1]),(L[1],L[2])):
                        if v.z-.02<=z<=u.z+.02:f=(u.z-z)/max(1e-3,u.z-v.z);ys.append(u.y+(v.y-u.y)*f)
                    ys.append(L[1].y*max(0,1-abs(z-L[1].z)*2.2)) if abs(z-L[1].z)<.45 else None
                b=s.sk0*(1+.3*max(0,min(1,-z/s.skl)));k=max(0,min(1,(.25-z)/.5));lo.append(min([-b]+[y-q-.06 for y in ys])*k-b*(1-k));hi.append(max([b]+[y+q+.06 for y in ys])*k+b*(1-k))
            lo=np.convolve(np.pad(lo,2,'edge'),[.1,.2,.4,.2,.1],'valid');hi=np.convolve(np.pad(hi,2,'edge'),[.1,.2,.4,.2,.1],'valid')
            for o,V0 in((s.skirt,s.skm[0]),(s.skz,s.skm[1])):
                if o is None:continue
                V=V0.copy();a=np.interp(V[:,2],zs,lo);b=np.interp(V[:,2],zs,hi);k=s.sk0*(1+.3*np.clip(-V[:,2]/s.skl,0,1));V[:,1]=(a+b)/2+V0[:,1]/k*(b-a)/2;s._drape(V,V0,[[Bi@v for v in leg] for leg in LG],4 if o is s.skz else 1);_setco(o,V)
    def _drape(s,V,V0,LG,per):
        """push the cloth outside the thighs and shins (no leg pokes through a skirt); per = points per hair, moved together with their root"""
        r0=s.d["LW"]*1.12+.07;x,y,z=(V[::per,i].copy() for i in range(3));fr=V0[::per,1]<0;top=np.clip((.1-z)/.35,0,1);new=y.copy()
        for leg in LG:
            for u,v in((leg[0],leg[1]),(leg[1],leg[2])):
                h=max(1e-3,u.z-v.z);n=max(.42,h/max(1e-3,(u-v).length));q=(u.z-z)/h;dz=np.maximum(np.maximum(u.z*0+z-u.z,v.z-z),0);q=np.clip(q,0,1);cx=u.x+(v.x-u.x)*q;cy=u.y+(v.y-u.y)*q
                r=r0*np.sqrt(np.clip(1-(dz/r0)**2,0,1));e=np.sqrt(np.clip(1-((x-cx)/np.maximum(r,1e-4))**2,0,1));ok=(np.abs(x-cx)<r)&(r>.02);ry=r/n*e
                new=np.where(ok&fr,np.minimum(new,cy-ry),new);new=np.where(ok&~fr,np.maximum(new,cy+ry),new)
        V[:,1]+=np.repeat((new-y)*top,per)[:len(V)]
def _cut(o,p,r):
    """remove the face opening from a hair cap"""
    import bmesh;b=bmesh.new();b.from_mesh(o.data);px,py,pz=p
    dl=[v for v in b.verts if (v.co.y<py+.35*r and v.co.z<pz+.25*r) or v.co.z<pz-.75*r];bmesh.ops.delete(b,geom=dl,context='VERTS');b.to_mesh(o.data);b.free();d=o.modifiers.new('s','SOLIDIFY');d.thickness=.09;d.offset=-1;ap(o);return o
REACH=[0.]
def ik3(a,b,A,B,pole):
    a,b=Vector(a),Vector(b);v=b-a;REACH[0]=max(REACH[0],v.length-A-B);D=max(.05,min(v.length,(A+B)*.9995));u=v.normalized() if v.length>1e-6 else Vector((0,0,-1));b=a+u*D;x=(A*A+D*D-B*B)/(2*D);h=math.sqrt(max(0,A*A-x*x));p=Vector(pole);p-=u*p.dot(u);p=p.normalized() if p.length>1e-6 else Vector((1,0,0));return a+u*x+p*h,b
def set_bone(o,a,b,fwd):
    """object hangs along local -Z from a to b; local -Y looks toward fwd"""
    z=(Vector(a)-Vector(b)).normalized();y=-Vector(fwd);y-=z*y.dot(z);y=y.normalized() if y.length>1e-4 else z.orthogonal().normalized();x=y.cross(z);o.matrix_local=Matrix(((x.x,y.x,z.x,a[0]),(x.y,y.y,z.y,a[1]),(x.z,y.z,z.z,a[2]),(0,0,0,1)))
# ------------------------------------------------------------------ scene
def gpu():
    """first GPU backend that has a device (Metal on Mac, OptiX / CUDA / HIP / oneAPI elsewhere); None = CPU"""
    cp=bpy.context.preferences.addons['cycles'].preferences
    for b in('METAL','OPTIX','CUDA','HIP','ONEAPI'):
        try:cp.compute_device_type=b
        except TypeError:continue
        cp.get_devices();L=[d for d in cp.devices if d.type==b]
        if L:
            for d in cp.devices:d.use=d.type==b
            return b
    return None
class Stage:
    """orthographic camera in frame pixels; everything stands on ground planes seen from `pitch` degrees above"""
    def __init__(s,pitch=14,samples=48,key=(-3,-4.5,6),e=3.,soft=.35,col=(1,.95,.87),amb=(.86,.84,.82),amb_e=.55,fill=.5,rim=1.1,size=(1920,1080),fuzz=1.,shadow=1.):
        bpy.ops.wm.read_factory_settings(use_empty=True);_M.clear();FUZZ[0]=fuzz;sc=s.sc=bpy.context.scene;s.key=key;s.W,s.H=size;s.p=math.radians(pitch);W,H=size
        for d,sz,en,c in((key,soft,e,col),((5,-4,2),1.2,fill,(.92,.96,1)),((2.5,5,4),.5,rim,(1,.93,.82))):
            l=bpy.data.lights.new('s','SUN');l.angle=sz;l.energy=en;l.color=c;o=bpy.data.objects.new('s',l);sc.collection.objects.link(o);o.rotation_euler=(-Vector(d)).to_track_quat('-Z','Y').to_euler()
            if en==rim or en==fill:l.use_shadow=True
        w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(*amb,1);bg.inputs[1].default_value=amb_e
        cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.clip_start=.1;cam.clip_end=2000;cam.ortho_scale=max(W,H)/100;c=bpy.data.objects.new('c',cam);sc.collection.objects.link(c);c.location=(W/200,-900,-H/200);c.rotation_euler=(math.pi/2,0,0);sc.camera=c
        r=sc.render;r.engine='CYCLES';r.film_transparent=True;r.resolution_x=W;r.resolution_y=H;sc.view_settings.view_transform='Standard';r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA';r.image_settings.compression=30
        dev=gpu()
        cy=sc.cycles;cy.device='GPU' if dev else 'CPU';cy.samples=samples;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.03;cy.use_denoising=True;cy.max_bounces=4;cy.diffuse_bounces=2;cy.glossy_bounces=2;r.use_persistent_data=True;r.use_border=True
        try:sc.cycles_curves.shape='RIBBONS'
        except Exception:pass
        s.grounds=[]
    def place(s,root,px,py,scale,yaw=0,ground=None,roll=0,dy=0.,cam=0):
        """put root's ground point at frame pixel (px,py); scale = frame px per puppet unit; yaw deg (0 = to the camera, -90 = profile left, +90 right)"""
        g=py if ground is None else ground;y=s.depth(g);root.matrix_world=T(px/100,y+dy,-py/100)@R(0,cam,0)@Matrix.Rotation(s.p,4,'X')@R(0,roll,yaw)@Matrix.Scale(scale,4)
    def depth(s,py):return -((py-540)/100)/math.tan(s.p) if s.p>.01 else 0.
    def ground(s,x0,x1,y0,y1):
        """shadow-catching strip of the real table between frame rows y0 (far) and y1 (near), columns x0..x1"""
        V=[(x/100,s.depth(y),-y/100) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))];o=_obj("ground",V,[(0,1,2,3)],mat("#808080","paper",bump=0.,var=0.),False);o.is_shadow_catcher=True;s.grounds.append(o);return o
    def shot(s,out,box=None):
        r=s.sc.render;x0,y0,x1,y1=box or (0,0,s.W,s.H);x0,y0=min(max(0,x0),s.W-16),min(max(0,y0),s.H-16);x1,y1=max(min(s.W,x1),x0+16),max(min(s.H,y1),y0+16);r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=max(0,x0)/s.W,min(s.W,x1)/s.W,1-min(s.H,y1)/s.H,1-max(0,y0)/s.H;r.filepath=out;bpy.ops.render.render(write_still=True)
    def show(s,o,v):
        for q in [o]+list(o.children_recursive):q.hide_render=not v

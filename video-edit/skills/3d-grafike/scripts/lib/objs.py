"""models for the non-human scenes"""
from cast import *
from p3d import _obj as mesh                                             # mesh(name, vertices, faces, material): your own shape
from cast import _obj
class Bird:
    """round felt bird; origin = body centre, facing -Y, height about 2 units"""
    def __init__(s,body="#E3B73F",belly="#EFD78C",beak="#D9812F",wing=None,mask=None,breast=None,legs=True,fz=1.):
        s.root=empty("bird");s.b=empty("bb",s.root);w=wing or body;m=mat(body,"felt",var=.12);A=lambda o,M=None:attach(o,s.b,M);F=lambda o,k=1.8,l=.06:(fuzz(o,900*k*fz,l,.0032,lay=.8),o)[1]
        A(F(lump(sculpt([ball((.8,.86,.76),None,(0,.08,-.16)),ball((.64,.62,.6),None,(0,-.2,.42))],m,.04,8,"body"),.05,2)));A(F(sculpt([ball((.62,.5,.6),None,(0,-.36,-.27))],mat(breast or belly,"felt",var=.1),.04,4),1.8))
        if breast:A(F(sculpt([ball((.5,.4,.36),None,(0,-.34,-.52))],mat(belly,"felt"),.04,3)))
        if mask:A(F(sculpt([ball((.565,.545,.33),None,(0,-.19,.735))],mat(mask,"felt"),.04,3),1.6))
        bk=mat(beak,"clay",sss=0.);s.up=A(_cone(.15,.36,bk));s.lo=A(_cone(.12,.28,bk));s.beak(0)
        for sd in(-1,1):A(ball(.082,mat("#120F0E","gloss"),(sd*.36,-.68,.55)));A(ball(.02,mat("#FFFFFF","glow",e=1.2),(sd*.36-.018,-.733,.594)))
        s.t=A(F(sculpt([ball((.2,.42,.09),None,(-.09,.95,-.1),(.35,0,.18)),ball((.2,.42,.09),None,(.09,.95,-.1),(.35,0,-.18))],mat(w,"felt"),.03,4),1.5))
        s.w={}
        for sd in(-1,1):
            e=A(empty("wing"),T(sd*.68,-.02,.06));wm=mat(w,"felt");L=[ball((.62,.38,.1),None,(sd*.52,.06,0))]+[ball((.38,.13,.07),None,(sd*(.92-.06*k),.0+.18*k,-.0),(0,0,-sd*(.05+.28*k))) for k in range(4)]
            attach(F(sculpt(L,wm,.03,4,"wing"),1.6,.05),e);s.w[sd]=e
        s.legs=[]
        if legs:
            lg=mat("#C9702B","clay",sss=0.)
            for sd in(-1,1):
                e=A(empty("leg"),T(sd*.26,-.02,-.8));attach(tube([(0,0,0),(0,.03,-.2),(0,0,-.42)],.04,lg),e);[attach(tube([(0,0,-.41),(a,b,-.44)],[.036,.024],lg),e) for a,b in((0,-.26),(-.15,-.2),(.15,-.2),(0,.14))];s.legs.append(e)
    def beak(s,o):s.up.matrix_local=T(0,-.76,.44)@R(-4-16*o,0,0);s.lo.matrix_local=T(0,-.74,.38)@R(6+26*o,0,0)
    def pose(s,pitch=0,roll=0,flap=0,fold=0.,tuck=0.,beak=0.,squash=0.,head=0.):
        """flap deg up; fold 1 = wings along the body; tuck 1 = legs back"""
        s.b.matrix_local=R(pitch,roll,0)@Matrix.Diagonal((1+squash*.6,1+squash*.6,1-squash,1));s.beak(beak)
        for sd,e in s.w.items():
            dn=max(0,pitch);up=min(flap,16+(flap-16)*.45,36-.75*dn) if flap>16 else flap;sp=T(sd*.62,.28,.02)@R(0,0,sd*min(62,30+1.1*dn))@R(0,-sd*up,0);fo=T(sd*.74,.06,.12)@R(0,sd*74,0)@R(0,0,-sd*66)
            q=sp.to_quaternion().slerp(fo.to_quaternion(),fold);p=sp.translation.lerp(fo.translation,fold);e.matrix_local=Matrix.LocRotScale(p,q,None)
        for sd,e in zip((-1,1),s.legs):e.matrix_local=T(sd*.26,-.02,-.8)@R(68*tuck,0,0)
def _cone(r,L,m):
    o=loft([(0,r,r*.8),(L*.4,r*.8,r*.62),(L*.8,r*.34,r*.28),(L,.02,.02)],m,"cone",24,4);o.data.transform(R(90,0,0));return o
class Hare:
    """running hare: root = ground point under the body, facing -Y"""
    def __init__(s,fz=1.):
        s.root=empty("hare");s.b=empty("hb",s.root);m=mat("#A98458","felt",var=.2);l=mat("#E4D5B8","felt");F=lambda o,k=1.7,q=.07:(fuzz(o,900*k*fz,q,.0034,lay=.9),o)[1];s.F=F
        s.body=attach(F(sculpt([ball((.42,.78,.44),None,(0,.35,0)),ball((.38,.6,.4),None,(0,-.42,.03)),ball((.36,.42,.42),None,(0,.75,.02))],m,.04,8)),s.b);attach(F(ball((.3,.8,.2),l,(0,.05,-.3))),s.b);attach(F(ball((.17,.19,.19),l,(0,1.18,.18)),2.2,.1),s.b)
        s.h=empty("hh",s.b);attach(F(sculpt([ball((.27,.34,.28),None,(0,-.12,.12)),ball((.18,.22,.17),None,(0,-.4,.04)),ball((.2,.3,.22),None,(0,.12,-.08))],m,.035,6)),s.h);attach(ball((.05,.04,.035),mat("#8A5A4A","clay"),(0,-.62,.09)),s.h)
        for sd in(-1,1):attach(ball((.055,.06,.065),mat("#1A1210","gloss"),(sd*.235,-.2,.19)),s.h)
        s.e=[]
        for sd in(-1,1):
            e=empty("ear",s.h);attach(F(sculpt([ball((.105,.05,.46),None,(0,0,.42))],m,.025,3)),e);attach(ball((.06,.03,.34),mat("#D3A58A","felt"),(0,-.035,.42)),e);s.e.append((sd,e))
        s.L={}
        for k,(x,y,q) in dict(fl=(-.24,-.68,0),fr=(.24,-.68,0),bl=(-.27,.72,1),br=(.27,.72,1)).items():
            up=empty(k,s.b);r=.2 if q else .12;l1=.5 if q else .42;l2=.56 if q else .46;attach(F(capsule(l1,r,r*.62,m)),up);lo=empty(k+"l",up);attach(F(capsule(l2,r*.55,.075,m)),lo);ft=attach(F(sculpt([ball((.085,.24 if q else .13,.07),None,(0,-.14 if q else -.05,0))],l,.025,3)),lo,T(0,0,-l2));ft["q"]=l2;s.__dict__.setdefault("F_",{})[k]=ft;s.L[k]=(up,lo,x,y,l1,q)
    def pose(s,ph,z):
        """ph 0..1 of one bound; z = body height"""
        c=math.sin(TAU*ph);st=math.sin(math.pi*ph);s.b.matrix_local=T(0,0,z)@R(9*math.cos(TAU*ph),0,0);s.h.matrix_local=T(0,-.98,.34)@R(-9*math.cos(TAU*ph),0,0)
        for sd,e in s.e:e.matrix_local=T(sd*.12,.05,.3)@R(-34-24*st,sd*9,0)
        for k,(u,l,x,y,l1,q) in s.L.items():
            d=.05 if k[1]=="r" else 0;p=st if d==0 else math.sin(math.pi*min(1,ph+d))
            if q:a=-58+126*p;b=-(98-88*p)          # hind legs: gathered under (knee forward, shin back, paw flat) -> stretched back
            else:a=34-112*p;b=-18+10*p
            u.matrix_local=T(x,y,-.08)@R(a,0,0);l.matrix_local=T(0,0,-l1+.04)@R(-b if q else -b,0,0);ft=s.F_[k];ft.matrix_local=T(0,0,-ft["q"])@R(-(a-b)*(.8-.6*p) if q else 0,0,0)
class Snail:
    def __init__(s,fz=1.):
        s.root=empty("snail");f=mat("#CDB38E","clay",sss=.1);s.body=attach(sculpt([ball((.26,1.0,.13),None,(0,.1,.12)),ball((.22,.4,.2),None,(0,-.75,.2)),ball((.2,.24,.24),None,(0,-.98,.42)),ball((.12,.5,.06),None,(0,.95,.06))],f,.035,7),s.root);sh=mat("#A65F34","clay",sss=0.,var=.2);sd2=mat("#C98A55","clay",sss=0.)
        P=[];r=[]
        for k in range(60):a=k/59*TAU*2.4;q=.66*(1-k/59*.93);P.append((.17*(k/59)*0,.18+math.cos(a+2.2)*q*.62,.78+math.sin(a+2.2)*q*.62));r.append(.30*(1-k/59*.72))
        L=attach(join([tube(P,r,sh,"spir",8),sculpt([ball((.3,.55,.55),None,(0,.18,.78))],sh,.03,3)]),s.root);[attach(ball((.05,.05,.05),sd2,(0,0,0)),s.root,T(0,0,-9))]
        for sd in(-1,1):s.__dict__[f"a{sd}"]=attach(join([tube([(0,0,0),(sd*.06,-.1,.24),(sd*.1,-.16,.46)],[.05,.035,.03],f),ball(.065,mat("#2A1C16","gloss"),(sd*.1,-.17,.48))]),s.root)
    def pose(s,t):
        k=math.sin(t*TAU*.55);s.body.matrix_local=Matrix.Diagonal((1-.03*k,1+.05*k,1-.04*k,1))
        for sd in(-1,1):getattr(s,f"a{sd}").matrix_local=T(sd*.08,-1.05,.58)@R(8*math.sin(t*2.3+sd),6*math.sin(t*1.7),0)
class Clock:
    """twin-bell alarm clock, feet at z=0, about 4.4 units high, dial faces -Y"""
    def __init__(s):
        s.root=empty("clock");s.b=empty("cb",s.root);g=mat("#B98C3C","metal",rough=.36);k=mat("#23201E","clay",sss=0.,rough=.4);A=lambda o,M=None:attach(o,s.b,M);C=1.95
        def disc(R0,y0,y1,m,e=.05):
            o=loft([(y0,R0*.93,R0*.93),(y0+e,R0,R0),(y1-e,R0,R0),(y1,R0*.93,R0*.93)],m,"disc",72,4);o.data.transform(T(0,0,C)@R(90,0,0));return o
        A(disc(1.42,-.42,.36,g,.12));A(disc(1.24,.3,.40,mat("#F3E8CE","paper")));A(torus(1.3,.1,g,T(0,-.4,C)@R(90,0,0)))
        for i in range(60):
            a=i*TAU/60;big=i%5==0;q=1.12;A(box((.05 if big else .02,.02,.17 if big else .07),k,bev=.005),T(math.sin(a)*q,-.41,C+math.cos(a)*q)@R(0,math.degrees(a),0))
        NUM={12:"12",3:"3",6:"6",9:"9"}
        for n,tx in NUM.items():
            cu=bpy.data.curves.new("n",'FONT');cu.body=tx;cu.size=.36;cu.extrude=.01;cu.align_x='CENTER';cu.align_y='CENTER';o=bpy.data.objects.new("n",cu);bpy.context.scene.collection.objects.link(o);cu.materials.append(k);a=n*TAU/12;A(o,T(math.sin(a)*.84,-.415,C+math.cos(a)*.84)@R(90,0,0))
        s.hr=A(empty("hr"),T(0,-.44,C));s.mn=A(empty("mn"),T(0,-.48,C));attach(sculpt([ball((.065,.03,.36),None,(0,0,.3)),ball((.04,.03,.12),None,(0,0,-.08))],k,.02,2),s.hr);attach(sculpt([ball((.05,.03,.52),None,(0,0,.44)),ball((.035,.03,.14),None,(0,0,-.1))],k,.02,2),s.mn);A(ball((.09,.06,.09),g),T(0,-.52,C));s.C=C
        for sd in(-1,1):
            be=loft([(-.02,.62,.62),(.06,.62,.62),(.28,.52,.52),(.44,.3,.3),(.5,.04,.04)],g,"bell",48,5);A(be,T(sd*.72,0,C+1.42)@R(0,sd*28,0));A(tube([(sd*.55,0,C+1.15),(sd*.68,0,C+1.5)],.07,g));A(ball(.09,g,(0,0,.54)),T(sd*.72,0,C+1.42)@R(0,sd*28,0));A(tube([(sd*.72,-.05,C-1.05),(sd*1.05,-.12,.08)],[.12,.09],g));A(ball(.12,g,(sd*1.05,-.12,.1)))
        s.hm=A(empty("hm"),T(0,0,C+1.4));attach(tube([(0,0,-.05),(0,0,.42)],.04,g),s.hm);attach(ball((.14,.1,.1),g,(0,0,.46)),s.hm);A(torus(.34,.05,g,T(0,.02,C+2.05)@R(90,0,0)))
    def set(s,minutes,ring=0.,t=0.):
        s.hr.matrix_local=T(0,-.44,s.C)@R(0,minutes/720*360,0);s.mn.matrix_local=T(0,-.48,s.C)@R(0,minutes%60*6,0);s.hm.matrix_local=T(0,0,s.C+1.4)@R(0,34*ring*math.sin(t*TAU*11),0);s.b.matrix_local=R(0,2.4*ring*math.sin(t*TAU*11+1),0)
def pot():
    """enamel pot, base at z=0; radius 1.35, height 1.75; returns root, soup, glow light"""
    r=empty("pot");m=mat("#2F8791","clay",sss=0.,rough=.22,var=.1);d=mat("#1E5C64","clay",sss=0.,rough=.25)
    a=loft([(0,1.12,1.12),(.05,1.24,1.24),(.4,1.33,1.33),(1.55,1.35,1.35),(1.7,1.38,1.38)],m,"pot",72,5,cap=False);i=loft([(.35,1.2,1.2),(1.68,1.27,1.27)],mat("#D9E3DC","clay",sss=0.,rough=.25),"in",72,2,cap=False);attach(a,r);attach(i,r);attach(torus(1.33,.06,d,T(0,0,1.71)),r);attach(loft([(0,1.1,1.1),(.04,1.1,1.1)],d,"bt",48,2),r)
    for sd in(-1,1):attach(tube([(sd*1.3,-.38,1.28),(sd*1.72,-.32,1.36),(sd*1.72,.32,1.36),(sd*1.3,.38,1.28)],.1,d),r)
    s=attach(lump(loft([(1.3,1.24,1.24),(1.36,1.24,1.24)],mat("#C9803C","clay",sss=.3,rough=.35),"soup",48,2),.05,3),r)
    for k,(x,y,c) in enumerate([(-.5,-.4,"#5D8A3F"),(.4,-.6,"#D9A33A"),(.1,.1,"#5D8A3F"),(-.2,-.75,"#E0C08A"),(.75,.05,"#C9573A")]):attach(ball((.16,.14,.1),mat(c,"clay"),(x,y,1.38)),r)
    return r,s
def bulb():
    r=empty("bulb");attach(sculpt([ball((.42,.42,.42),None,(0,0,.5)),ball((.27,.27,.38),None,(0,0,.1))],mat("#FFE39A","glow",e=1.5),.03,4),r);attach(loft([(-.5,.12,.12),(-.42,.2,.2),(-.34,.17,.17),(-.28,.21,.21),(-.2,.18,.18),(-.14,.22,.22),(-.05,.2,.2)],mat("#A9A6A0","metal"),"sc",28,3),r);return r
def hills(w,h,seed,green=True,dep=1.6,fz=1.):
    """rolling land w x h units, base z=0: three soft ridges, bushes (green) or craters (moon)"""
    r=empty("hills");g=np.random.default_rng(seed);C=["#8FAA68","#7C9A5B","#67874E"] if green else ["#A5A9B2","#969BA6","#868C99"]
    for row in range(3):
        nx,ny=170,34;X=np.linspace(-w/2,w/2,nx);k=[(g.uniform(-w/2,w/2),g.uniform(w*.09,w*.17),g.uniform(.5,1.)) for _ in range(6)];H0=np.zeros(nx)
        for c,q,a in k:H0=np.maximum(H0,a*np.exp(-((X-c)/q)**2))
        H0=(.5+.5*H0)*h*(1-.27*(2-row) if False else 1-.24*(2-(2-row)));e=np.clip((1-np.abs(X)/(w/2))/.16,0,1);H0*=np.sqrt(1-(1-e)**2);V=[];y0=-dep*row*.62
        for j in range(ny):
            t=j/(ny-1)*math.pi;V+=[(x,y0-math.cos(t)*dep*.62,math.sin(t)**.8*z) for x,z in zip(X,H0)]
        V=np.array(V)
        if not green:                                                       # craters pressed into the near side
            for _ in range(int(w*.9)):
                i=g.integers(12,nx-12);j=g.integers(5,int(ny*.46));c=V[j*nx+i].copy();q=g.uniform(.12,.34);d=np.linalg.norm(V-c,axis=1)/q;n=np.array([0,-.75,.66]);V=V+n*(np.where(d<1,-.30*q*(1-d**2),0)+.16*q*np.exp(-((d-1.05)/.22)**2))[:,None]
        F=[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)];o=_obj("land",[tuple(v) for v in V],F,mat(C[row],"felt" if green else "clay",**({} if green else dict(sss=0.)),var=.2),True);o=lump(o,.05,1.2,seed+row);attach(o,r)
        if green:fuzz(o,300*fz,.11,.0055,lay=.7,seed=row)
        if green:
            for _ in range(int(w*.42)):
                i=g.integers(10,nx-10);j=g.integers(6,int(ny*.45));v=V[j*nx+i];b=g.uniform(.13,.3);u=lump(ball((b,b,b*.95),mat("#4E6E42","felt")),.05,4,int(i));attach(u,r,T(*v));fuzz(u,900*fz,.07,.005,lay=.9,seed=int(i))
    return r
def sun(fz=1.):
    r=empty("sun");m=mat("#F0C65A","felt",var=.1);o=lump(ball(1.0,m),.05,2);attach(o,r);fuzz(o,900*fz,.07,.004,lay=.8);s2=empty("rays",r);n=14
    for k in range(n):a=k*TAU/n;q=attach(sculpt([ball((.13,.1,.27 if k%2 else .2),None,(0,0,1.36))],mat("#E59A3C" if k%2 else "#EDB54B","felt"),.03,3),s2,R(0,math.degrees(a),0));fuzz(q,900*fz,.05,.004,seed=k)
    return r,s2
def planet(fz=1.):
    r=empty("planet");b=lump(ball(1.0,mat("#D9B07A","clay",sss=0.,var=.2)),.04,2);attach(b,r)
    for z,c in((-.45,"#C08A5E"),(-.1,"#EAD0A0"),(.28,"#C9986A"),(.58,"#E3C08C")):q=math.sqrt(1-z*z);attach(loft([(z-.07,q*1.005+.008,q*1.005+.008),(z+.07,q*.985+.008,q*.985+.008)],mat(c,"clay",sss=0.),"bd",64,2),r)
    m=mat("#C7A78E","clay",sss=0.);attach(loft([(-.03,1.45,1.45),(.03,1.45,1.45),(.03,1.95,1.95),(-.03,1.95,1.95),(-.03,1.45,1.45)],m,"ring",80,1,cap=False),r);return r
def rocket():
    """base of the engine at z=0, 5.2 high"""
    r=empty("rocket");m=mat("#EDE4CF","clay",sss=0.,rough=.45);c=mat("#B65738","clay",sss=0.,rough=.45);attach(lump(loft([(.35,.62,.62),(.7,.82,.82),(2.0,.95,.95),(3.3,.75,.75),(3.9,.55,.55)],m,"b",56,6),.03,1.5),r);attach(loft([(3.85,.57,.57),(4.4,.36,.36),(5.0,.1,.1),(5.1,.02,.02)],c,"nose",56,6),r);attach(loft([(0,.5,.5),(.2,.42,.42),(.4,.55,.55)],mat("#6E727A","metal"),"noz",40,4),r)
    attach(torus(.34,.08,mat("#8B8F98","metal"),T(0,-.87,2.6)@R(86,0,0)),r);attach(ball((.31,.12,.31),mat("#1E3A5E","glass"),(0,-.84,2.6)),r)
    for k in range(4):o=plate([(.6,1.5),(1.05,1.0),(1.45,-.15),(1.15,-.1),(.6,.45)],.16,c,"fin",.05);attach(o,r,R(0,0,45+90*k))
    f=empty("flame",r);
    for q,cc,e in((1.,"#F08A3C",2.2),(.62,"#FFE08A",3.2)):attach(sculpt([ball((.42*q,.42*q,.5*q),None,(0,0,-.2)),ball((.28*q,.28*q,.75*q),None,(0,0,-.75*q)),ball((.12*q,.12*q,.5*q),None,(0,0,-1.4*q))],mat(cc,"glow",e=e),.04,4),f,T(0,-.25 if q<1 else 0,0))
    return r,f
def rover():
    """lunar rover facing left (-X), wheels on z=0"""
    r=empty("rover");g=mat("#B8B4AC","clay",sss=0.);k=mat("#3B3A3C","clay",sss=0.,rough=.8);W=[];attach(box((2.5,1.2,.3),g,(0,0,.75),bev=.08),r);attach(box((.8,1.0,.3),mat("#C9A24E","metal"),(.6,0,1.0),bev=.08),r)
    for x in(-1.,0,1.):
        for y in(-.75,.75):
            e=empty("w",r);e.location=(x,y,.42);attach(torus(.3,.13,k,R(90,0,0)),e);attach(loft([(-.12,.2,.2),(.12,.2,.2)],g,"hub",24,1),e,R(90,0,0));[attach(box((.09,.3,.09),k,(math.cos(a)*.42,0,math.sin(a)*.42),bev=.02),e) for a in np.arange(9)*TAU/9];W.append(e)
    attach(tube([(1.0,.2,.9),(1.1,.2,2.0)],.05,g),r);d=loft([(0,.05,.05),(.12,.35,.35),(.24,.5,.5)],mat("#E9E2D2","clay",sss=0.),"dish",40,4,cap=False);d.modifiers.new('s','SOLIDIFY').thickness=.05;attach(d,r,T(1.1,.2,2.0)@R(30,-40,0));attach(ball(.07,g,(1.1,.2,2.02)),r);attach(tube([(-1.1,0,.9),(-1.15,0,1.45)],.045,g),r);attach(box((.3,.22,.2),mat("#2B2D33","clay",sss=0.),(-1.17,0,1.5),bev=.04),r);return r,W
def star(c="#F4DFA6"):
    r=empty("star");P=[]
    for k in range(10):a=k*TAU/10;q=1. if k%2==0 else .46;P.append((math.sin(a)*q,math.cos(a)*q))
    o=plate(P,.34,mat(c,"felt"),"star",.09);attach(o,r);fuzz(o,900,.05,.004);attach(o,r);return r
def bike(fz=1.):
    """bicycle facing -Y, wheels on z=0, wheel radius .72; returns root, wheels, crank"""
    r=empty("bike");k=mat("#2E2C2E","clay",sss=0.,rough=.7);c=mat("#A5492F","clay",sss=0.,rough=.35);g=mat("#A9A6A0","metal");W=[]
    for y in(-1.15,1.15):
        e=empty("wh",r);e.location=(0,y,.8);attach(torus(.7,.075,k,R(0,90,0)),e);attach(torus(.62,.03,g,R(0,90,0)),e);[attach(tube([(0,0,0),(0,math.cos(a)*.62,math.sin(a)*.62)],.014,g,res=3),e) for a in np.arange(12)*TAU/12];attach(ball(.08,g),e);W.append(e)
    A=lambda *P,q=.055,m=c:attach(tube(list(P),q,m),r)
    BB=(0,.12,.72);ST=(0,.5,1.85);HD=(0,-.72,1.9);A(BB,ST);A(BB,(0,-.76,1.7));A((0,.42,1.65),HD);A((0,-.68,2.15),(0,-.82,1.6),(0,-1.15,.8));
    for x in(-.07,.07):A((x,1.15,.8),(x,.42,1.65),q=.035);A((x,1.15,.8),(x,.12,.72),q=.035)
    A((-.42,-.45,2.3),(-.3,-.7,2.3),(.3,-.7,2.3),(.42,-.45,2.3),q=.045,m=g);A((0,-.68,2.1),(0,-.7,2.3),q=.045,m=g);attach(sculpt([ball((.2,.32,.09),None,(0,.52,1.95))],mat("#5A3B28","clay",sss=0.),.03,3),r)
    cr=empty("crank",r);cr.location=BB
    for sd in(-1,1):attach(tube([(sd*.12,0,0),(sd*.12,0,sd*.3)],.035,g),cr);attach(box((.22,.3,.06),k,(sd*.24,0,sd*.3),bev=.02),cr)
    attach(torus(.17,.03,g,R(0,90,0)),cr)
    b=attach(box((.8,.55,.5),mat("#8A5B37","wood"),(0,1.2,1.85),bev=.05),r);[attach(box((.5,.36,.05),mat("#F1E8D4","paper"),(.02*i,1.18,2.12+.05*i),(0,0,.1*i),bev=.01),r) for i in range(3)];return r,W,cr

# ------------------------------------------------------------------ instruments, seats, popcorn
def guitar():
    """body centre at origin, front faces -Y, neck along +X, about 4 units long"""
    r=empty("gt");w=mat("#C98F45","wood",rough=.35);e=mat("#6B3F22","wood",rough=.35);k=mat("#2A1C14","clay",sss=0.)
    def out(q):
        P=[]
        for a in np.linspace(0,TAU,72,endpoint=False):
            x=math.cos(a);R0=.72+.13*math.cos(2*a)-.12*math.cos(a);P.append((x*R0*1.25*q,math.sin(a)*R0*q))
        return P
    attach(plate(out(1.),.36,e,"gb",.05),r,T(0,0,0));attach(plate(out(.95),.06,w,"gt",.02),r,T(0,-.19,0));attach(loft([(0,.23,.23),(.02,.23,.23)],k,"hole",36,1),r,T(.22,-.225,0)@R(90,0,0));attach(torus(.25,.03,e,T(.22,-.23,0)@R(90,0,0)),r)
    attach(box((1.95,.12,.2),e,(1.75,-.2,0),bev=.03),r);attach(box((.5,.1,.3),e,(2.9,-.16,0),bev=.03),r);attach(box((.1,.07,.5),k,(-.5,-.25,0),bev=.02),r)
    for i in range(6):attach(tube([(-.5,-.3,-.075+.03*i),(2.75,-.285,-.06+.024*i)],.006,mat("#E3D9BE","metal"),res=3),r)
    for i in range(6):attach(ball(.045,mat("#C9C2B0","metal"),(2.75+.12*(i%3),-.16,.19 if i<3 else -.19)),r)
    return r
def fiddle(h=1.,col="#8A4A26",bout=1.,peg=False):
    """violin family: body centre at origin, front -Y, neck +Z; body 2*bout high"""
    r=empty("fd");w=mat(col,"wood",rough=.3);d=mat("#3A2216","wood",rough=.35);P=[]
    for a in np.linspace(0,TAU,84,endpoint=False):
        z=math.cos(a);wd=.56 if z<0 else .47;x=math.sin(a);q=1-.36*math.exp(-((z+.02)/.2)**2);P.append((x*wd*q*bout*(1+.12*abs(z)),z*bout))
    D=.34*bout if peg else .22*bout;attach(plate(P,D,w,"vb",.05*bout),r);attach(ball((.4*bout,.09*bout,.8*bout),w,(0,-D*.42,0)),r)
    attach(box((.12*bout,.1*bout,1.35*h*bout),d,(0,-D*.6,bout*.55+.68*h*bout),bev=.02),r);attach(ball((.1*bout,.14*bout,.14*bout),w,(0,-D*.5,bout*.55+1.42*h*bout)),r);attach(box((.36*bout,.05*bout,.14*bout),d,(0,-D*.75,-.18*bout),bev=.01),r);attach(box((.16*bout,.05*bout,.5*bout),d,(0,-D*.7,-.62*bout),bev=.02),r)
    for sd in(-1,1):
        attach(tube([(sd*.2*bout,-D*.76,.12*bout),(sd*.15*bout,-D*.78,-.02*bout),(sd*.21*bout,-D*.76,-.16*bout)],.016*bout,d),r)
    for i in range(4):attach(tube([((i-1.5)*.05*bout,-D*.86,-.4*bout),((i-1.5)*.05*bout,-D*1.02,-.18*bout),((i-1.5)*.025*bout,-D*.86,bout*.55+1.3*h*bout)],.007*bout,mat("#D8CDB2","metal"),res=3),r)
    if peg:attach(tube([(0,0,-bout),(0,0,-bout-.42)],.035,mat("#A9A6A0","metal")),r)
    return r
def bow_(L=2.1):
    r=empty("bow");attach(tube([(0,0,0),(L*.5,0,.035),(L,0,.05)],.028,mat("#5A3218","wood")),r);attach(box((L*.96,.03,.012),mat("#EFE8D6","paper"),(L*.49,0,-.07),bev=.004),r);attach(box((.12,.05,.12),mat("#2A1C14","clay",sss=0.),(.06,0,-.04),bev=.01),r);return r
def stool(h=1.6,r0=.5):
    r=empty("stool");w=mat("#8A5A34","wood");attach(loft([(h-.12,r0,r0),(h,r0,r0)],w,"seat",40,3),r);[attach(tube([(math.cos(a)*r0*.6,math.sin(a)*r0*.6,h-.1),(math.cos(a)*r0*1.0,math.sin(a)*r0*1.0,0)],.06,w),r) for a in(.8,2.36,3.93,5.5)];attach(torus(r0*.8,.03,w,T(0,0,h*.42)),r);return r
def seatback(w=4.2,h=2.6):
    """cinema seat seen from behind: plush red back, top at z=0"""
    r=empty("seat");m=mat("#A3403A","felt",var=.1);d=mat("#7F2E2A","felt",var=.1);o=lump(sculpt([ball((w*.48,.36,.55),None,(0,0,-.55)),box((w*.94,.62,h),None,(0,0,-.6-h/2),bev=.25)],m,.07,8),.05,1.2);attach(o,r);fuzz(o,620,.05,.0045,lay=.8)
    attach(tube([(-w*.42,.33,-.55),(0,.39,-.2),(w*.42,.33,-.55)],.035,d),r);[attach(ball((.09,.05,.09),d,(x*w*.22,.37,-1.35)),r) for x in(-1,0,1)];return r
def popcorn():
    r=empty("pop");n=16
    for k in range(n):
        a,b=k*TAU/n,(k+1)*TAU/n;V=[(math.sin(q)*rr,-math.cos(q)*rr,z) for z,rr in((-.75,.4),(.6,.62)) for q in(a,(a+b)/2,b)];attach(_obj("st",V,[(0,1,4,3),(1,2,5,4)],mat("#B8433A" if k%2 else "#F1E6CF","paper"),True),r)
    g=np.random.default_rng(4)
    for k in range(46):a=g.uniform(0,TAU);q=math.sqrt(g.uniform(0,1))*.56;attach(lump(ball(g.uniform(.11,.17),mat("#F6E7BE" if k%3 else "#EBCB82","clay",sss=.2)),.09,5,k),r,T(math.cos(a)*q,math.sin(a)*q,.62+.3*(1-q/.56)*g.uniform(.4,1)+.04))
    return r
def wand():
    """marshalling wand, grip at origin, points +Z"""
    r=empty("wand");attach(capsule(.42,.075,.075,mat("#2A2B2F","clay",sss=0.,rough=.5)),r,T(0,0,.12));attach(sculpt([ball((.13,.13,.62),None,(0,0,.85)),ball((.1,.1,.3),None,(0,0,.32))],mat("#FF7420","glow",e=1.35),.03,3),r);return r
def grounded(o):
    """a root whose origin is in the middle (bird, avocado, phone, guitar, star...) -> new root that STANDS on the surface: use it in st.place and in the layers"""
    o=o[0] if isinstance(o,tuple) else getattr(o,"root",o);bpy.context.view_layer.update();I=o.matrix_world.inverted();z=min(((I@c.matrix_world@v.co).z for c in [o]+list(o.children_recursive) if c.type=="MESH" for v in c.data.vertices),default=0.)
    e=empty(o.name+"_g");o.parent=e;o.matrix_local=T(0,0,-z);return e

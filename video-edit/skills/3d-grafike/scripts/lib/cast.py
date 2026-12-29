"""the cast: costumes and props built on p3d.Puppet"""
from p3d import *
from p3d import _obj
def torus(R0,r,m,M=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R0,minor_radius=r,major_segments=48,minor_segments=16);o=bpy.context.object;o.data.transform(M) if M is not None else None;o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));o.data.materials.append(m);return o
def buttons(s,n=4,cols=1,col="#4A3B30",z0=.55,z1=.85):
    d=s.d;t=d["T"]
    for i in range(n):
        for j in range(cols):
            x=(j-(cols-1)/2)*.36;z=t*(z0-.42+(z1-z0+.42)*i/max(1,n-1))*.92;attach(ball((.055,.03,.055),mat(col,"clay",sss=0.),(x,-d["D"]*1.04-.02+abs(x)*.18,z)),s.body)
def book(m="#8A4B2E"):
    """opens around its spine: returns root, setter(open 0..1, page 0..1)"""
    r=empty("book");A=[empty("bl",r),empty("br",r)];w,h=.98,1.3;cv=mat(m,"clay",sss=0.);pg=mat("#F1E6CC","paper");ink=mat("#6B5A48","paper")
    for sd,e in zip((-1,1),A):
        attach(box((w,.05,h),cv,(sd*w/2,0,0),bev=.02),e);attach(box((w*.93,.12,h*.93),pg,(sd*w*.47,-.08,0),bev=.03),e)
        for k in range(6):attach(box((w*(.62 if k%2 else .7),.012,.028),ink,(sd*w*.47-(0 if k%2==0 else .04),-.145,h*.32-k*h*.125),bev=.005),e)
    attach(box((w*.5,.02,.05),mat("#E9DCC0","clay",sss=0.),(w*.5,.03,h*.2),bev=.01),A[1]);attach(tube([(0,.02,-h/2),(0,.02,h/2)],.055,cv),r);P=empty("page",r);attach(box((w*.9,.012,h*.9),pg,(w*.46,0,0),bev=.004),P)
    def st(o,p=0):
        a=88*(1-o)+12*o;A[0].matrix_local=R(0,0,a);A[1].matrix_local=R(0,0,-a);P.matrix_local=T(0,-.16,0)@R(0,0,-14-150*p);P.children[0].hide_render=not(0<p<1)
    return r,st
def chefhat(s,r,z,A):
    m=mat("#EFE4CB","felt");A(s.F(lump(loft([(0,r*.98,r*.98),(r*.25,r*.98,r*.98),(r*.62,r*.94,r*.94)],m,"band",44,4),.02,2),.8),T(0,r*.06,z+r*.42));A(s.F(sculpt([ball(r*.62,None,(math.cos(a)*r*.62,math.sin(a)*r*.62+r*.08,z+r*1.42)) for a in np.arange(6)*TAU/6]+[ball(r*.85,None,(0,r*.08,z+r*1.55)),ball((r*.86,r*.86,r*.3),None,(0,r*.06,z+r*1.05))],m,.05,3),1.,.06))
def chef_extra(s):
    d=s.d;t=d["T"];m=mat("#B9592F","cloth");attach(s.F(sculpt([ball((.36,.34,.13),None,(0,0,t+.05)),ball((.13,.12,.12),None,(0,-.36,t-.02)),ball((.12,.07,.26),None,(-.11,-.41,t-.26),(0,.35,0)),ball((.12,.07,.26),None,(.11,-.41,t-.26),(0,-.35,0))],m,.03,3),.5,.03),s.body);buttons(s,3,2,"#5A4636",.5,.8)
CHEF=dict(skin="#E8B692",nose="#D98A6C",hair="#4A3022",mustache=1,hat=chefhat,top="#EDE1C6",leg="#566884",shoe="#3B2A22",extra=chef_extra,cuff="#F4EBD6",dims=dict(HR=.66))
def cap(col,badge=None,peak="#22252C"):
    def f(s,r,z,A):
        m=mat(col,"felt");A(s.F(lump(loft([(0,r*1.0,r*1.0),(r*.22,r*1.02,r*1.02),(r*.4,r*1.3,r*1.25),(r*.62,r*1.22,r*1.18),(r*.74,r*.7,r*.7),(r*.76,.02,.02)],m,"cap",44,5),.02,2)),T(0,r*.06,z+r*.4));A(sculpt([ball((r*.72,r*.5,r*.07),None,(0,-r*.98,z+r*.42),(.28,0,0))],mat(peak,"clay",sss=0.,rough=.3),.025,2))
        if badge:A(ball((r*.14,r*.06,r*.14),mat(badge,"metal"),(0,-r*1.1,z+r*.78)))
    return f
def basecap(col):
    def f(s,r,z,A):
        m=mat(col,"felt");A(s.F(_dome(r*1.07,m),1.),T(0,r*.06,z+r*.28));A(s.F(sculpt([ball((r*.7,r*.62,r*.08),None,(0,-r*1.08,z+r*.33),(.16,0,0))],m,.03,2),.8))
    return f
def _dome(r,m):return lump(loft([(0,r,r),(r*.35,r*.98,r*.98),(r*.68,r*.78,r*.78),(r*.88,r*.45,r*.45),(r*.95,.02,.02)],m,"dome",44,5),.02,2)
def fedora(col,band="#2E2622"):
    def f(s,r,z,A):
        m=mat(col,"felt");M=T(0,r*.05,z+r*.42)@R(-6,0,0);A(s.F(lump(loft([(-.02,r*1.62,r*1.75),(.03,r*1.66,r*1.8),(.07,r*1.1,r*1.15)],m,"brim",52,4),.03,1.2),.8,.035),M);A(s.F(lump(loft([(0,r*1.04,r*1.08),(r*.5,r*.98,r*1.02),(r*.86,r*.8,r*.92),(r*.9,r*.45,r*.6),(r*.8,.02,.02)],m,"crown",44,6),.03,2),.8,.035),M);A(loft([(.05,r*1.08,r*1.12),(.2,r*1.07,r*1.11)],mat(band,"cloth"),"hb",44,3),M)
    return f
def suit_extra(tie="#B78A55",shirt="#EDE3CE"):
    def f(s):
        d=s.d;t=d["T"];y=-d["D"];attach(sculpt([ball((.2,.06,.42),None,(0,y*.93,t-.42),(-.16,0,0))],mat(shirt,"cloth"),.03,2),s.body);attach(sculpt([ball((.075,.05,.09),None,(0,y*.95-.03,t-.2)),ball((.085,.04,.4),None,(0,y*1.03-.03,t-.6),(-.12,0,0))],mat(tie,"cloth"),.022,2),s.body)
        for sd in(-1,1):attach(sculpt([ball((.13,.05,.46),None,(sd*.24,y*.98,t-.42),(-.14,sd*.42,0))],mat(s.c["top"],"felt"),.028,2),s.body)
        buttons(s,2,1,"#3A3230",.5,.62)
    return f
def vest_extra(col,shirt=None,shiny=None):
    def f(s):
        d=s.d;t=d["T"];w,dp=d["SW"],d["D"];m=mat(col,"felt");attach(s.F(lump(loft([(-.3,w*.96,dp*1.16),(t*.1,w*.93,dp*1.12),(t*.34,w*.92,dp*1.1),(t*.62,w*.99,dp*1.12),(t-.3,w*.96,dp*1.02),(t-.1,w*.72,dp*.86)],m,"vest",48,5,2.35),.02,2)),s.body)
        if shirt:attach(sculpt([ball((.2,.05,.5),None,(0,-dp*1.08,t-.5),(-.12,0,0))],mat(shirt,"cloth"),.03,2),s.body)
        if shiny:
            for z in(t*.18,t*.42):attach(loft([(z-.07,w*.95,dp*1.17),(z+.07,w*.95,dp*1.17)],mat(shiny,"cloth"),"refl",48,2,2.35),s.body)
            for sd in(-1,1):attach(tube([(sd*.36,-dp*1.13,t*.42),(sd*.38,-dp*1.18,t*.7),(sd*.36,-dp*.9,t-.12)],.06,mat(shiny,"cloth")),s.body)
        else:buttons(s,3,1,"#2C231E",.5,.68)
    return f
# ================================================================== the people of the course
def phone(col="#22262E",scr="#BFE0F2"):
    r=empty("phone");attach(box((.42,.06,.82),mat(col,"clay",sss=0.,rough=.35),bev=.05),r);attach(box((.36,.02,.72),mat(scr,"glow",e=.9),(0,-.035,0),bev=.02),r);return r
def gavel():
    r=empty("gavel");w=mat("#7A4A2B","wood");attach(tube([(0,0,-.35),(0,0,.75)],.065,w),r);o=loft([(-.34,.2,.2),(-.28,.23,.23),(-.2,.18,.18),(.2,.18,.18),(.28,.23,.23),(.34,.2,.2)],w,"gh",32,4);o.data.transform(T(0,0,.8)@R(0,90,0));attach(o,r);return r
def oldphone():
    """1950s desk phone: base + receiver"""
    r=empty("tel");m=mat("#24262B","clay",sss=0.,rough=.28);attach(sculpt([box((.85,.62,.2),None,(0,0,.1)),box((.62,.42,.34),None,(0,.04,.3)),box((.5,.3,.2),None,(0,.08,.46))],m,.03,5),r);o=loft([(0,.17,.17),(.05,.17,.17)],mat("#D9D2C0","paper"),"dial",32,2);o.data.transform(T(0,-.25,.33)@R(62,0,0));attach(o,r)
    h=empty("rcv");attach(sculpt([ball((.17,.17,.12),None,(-.4,0,0)),ball((.17,.17,.12),None,(.4,0,0)),ball((.46,.08,.08),None,(0,0,.12))],m,.025,4),h);return r,h
def stack(n=6,seed=0):
    r=empty("stack");C=["#B9705F","#5D6F92","#C9A24E","#7E9A78","#E6DAC0","#6E8FA8"];g=np.random.default_rng(4)
    for k in range(n):attach(box((1.05,.78,.115),mat(C[k%6],"paper"),(g.uniform(-.05,.05),g.uniform(-.04,.04),.06+k*.125),(0,0,g.uniform(-.1,.1)),bev=.02),r);attach(box((.98,.74,.09),mat("#F0E7D2","paper"),(.04,-.03,.06+k*.125),bev=.01),r)
    return r
def judge_extra(s):
    d=s.d;t=d["T"];y=-d["D"];m=mat("#F1ECDF","cloth");attach(sculpt([ball((.24,.09,.1),None,(0,y*.8,t-.08)),ball((.11,.045,.33),None,(-.1,y*1.02,t-.4),(-.1,.16,0)),ball((.11,.045,.33),None,(.1,y*1.02,t-.4),(-.1,-.16,0))],m,.025,2),s.body)
    k=mat("#2B2C33","felt")
    for sd in(-1,1):attach(tube([(sd*.2,y*.98,t-.15),(sd*.26,y*1.14,t*.5),(sd*.28,y*1.12,.1)],.06,k),s.body)
def astro_extra(s):
    d=s.d;t=d["T"];m=mat("#CFC8BA","felt");attach(s.F(sculpt([box((1.15,.62,1.75),None,(0,d["D"]+.32,t*.58),bev=.15)],m,.05,6)),s.body);g=mat("#A8A296","clay",sss=0.)
    attach(box((.62,.16,.44),g,(0,-d["D"]*1.08-.02,t*.6),bev=.05),s.body)
    for k,c in enumerate(["#B9592F","#4E6E92","#C9A24E"]):attach(ball((.06,.04,.06),mat(c,"clay",sss=0.),(-.18+.18*k,-d["D"]*1.08-.12,t*.6+.08)),s.body)
    for z in(-.1,):attach(loft([(z-.07,d["SW"]*.98,d["D"]*1.16),(z+.07,d["SW"]*.98,d["D"]*1.16)],g,"belt",48,2,2.35),s.body)
    attach(tube([(-.35,-d["D"],t*.5),(-.75,-d["D"]*.9,t*.35),(-.7,d["D"]*.6,t*.3)],.06,g),s.body)
def post_extra(s):
    d=s.d;t=d["T"];buttons(s,4,1,"#C0A15A",.5,.85);lt=mat("#7A4B2C","clay",sss=0.,rough=.6)
    attach(sculpt([box((.36,.95,.72),None,(d["SW"]+.18,.05,-.12),bev=.1)],lt,.035,4),s.body);attach(box((.08,.98,.42),mat("#8C5936","clay",sss=0.,rough=.6),(d["SW"]+.37,.05,.06),bev=.05),s.body)
    y=d["D"];attach(tube([(d["SW"]+.1,-.35,.2),(.3,-y*1.12,t*.55),(-.35,-y*.95,t-.25),(-.42,0,t+.02),(-.3,y*.98,t-.3),(.35,y*1.1,t*.5),(d["SW"]+.1,.45,.2)],.055,lt),s.body)
    for sd in(-1,1):attach(sculpt([ball((.17,.07,.1),None,(sd*.17,-y*.86,t-.08),(0,sd*.5,0))],mat("#43536F","felt"),.025,2),s.body)
def collar(col):
    def f(s):
        d=s.d;t=d["T"]
        for sd in(-1,1):attach(sculpt([ball((.17,.07,.1),None,(sd*.16,-d["D"]*.84,t-.07),(0,sd*.5,0))],mat(col,"cloth"),.025,2),s.body)
    return f
def widehat(col,band="#5A4636"):
    def f(s,r,z,A):
        m=mat(col,"felt");M=T(0,r*.12,z+r*.5)@R(-10,0,0);A(s.F(lump(loft([(-.03,r*2.0,r*2.0),(.03,r*2.02,r*2.02),(.07,r*1.1,r*1.12)],m,"brim",56,4),.05,1.),.8,.035),M);A(s.F(_dome(r*1.04,m),.8,.035),M);A(loft([(.05,r*1.07,r*1.07),(.18,r*1.06,r*1.06)],mat(band,"cloth"),"hb",44,3),M)
    return f
def bow(col):
    def f(s,r,z,A):A(sculpt([ball((r*.24,r*.1,r*.17),None,(sd*r*.26+r*.5,-r*.25,z+r*.95),(0,sd*.4,0)) for sd in(-1,1)]+[ball(r*.09,None,(r*.5,-r*.28,z+r*.95))],mat(col,"cloth"),.022,2))
    return f
AD=dict(L1=1.6,L2=1.58,SOLE=.14,T=2.3);KD=dict(L1=1.04,L2=1.0,SOLE=.11,T=1.62,HR=.6,NK=.08,UA=.76,FA=.72,LW=.25,AW=.19,SW=.56,HW=.2,D=.36);WD=dict(AD,SW=.6,AW=.2,D=.37,HW=.22)
WITNESS=dict(skin="#E3B48F",hair="#5A3E2B",top="#6F86A8",leg="#7A6450",dims=AD,extra=suit_extra("#A8583E"))
JUDGE=dict(skin="#E0AF8C",hair="#C9C6C0",hairstyle="short",top="#33343C",leg="#2B2C33",robe=1.75,dims=dict(AD,AW=.29),extra=judge_extra,glasses=1)
ASTRO=dict(helmet=1,top="#E8E1D0",leg="#E8E1D0",shoe="#9C968A",glove="#B5AFA2",dims=dict(L1=1.58,L2=1.5,SOLE=.18,T=2.25,HR=.68,LW=.4,AW=.32,SW=.8,D=.55,HW=.34,NK=.0),extra=astro_extra)
POSTMAN=dict(skin="#E0AE88",hair="#4A3527",mustache=1,top="#566A8C",leg="#4A5B78",hat=cap("#566A8C","#C9A24E"),dims=AD,extra=post_extra)
VIEWER=dict(skin="#E3B48F",hair="#5A3E2B",top="#6A86A6",leg="#7A6450",dims=AD,topkw=dict(),extra=collar("#E9DFC9"))
BOY=dict(skin="#E8B994",hair="#6A4630",top="#E4D3B4",topkw=dict(stripe=("#6F86A8",.42)),armkw={},leg="#7A6450",shorts=1,bareleg="shin",hat=basecap("#B9592F"),dims=KD)
GIRL=dict(skin="#E8B994",hair="#5A3826",hairstyle="long",top="#D1A347",robe=.95,flare=1.35,bareleg="all",leg="#D1A347",shoe="#A8604E",hat=bow("#A8604E"),dims=KD)
WOMAN=dict(skin="#E6B591",hair="#7A4A2E",hairstyle="bun",top="#C07A72",robe=1.75,flare=1.25,bareleg="all",leg="#C07A72",shoe="#6E3F3A",dims=WD)
CELEB=dict(skin="#D9A27C",hair="#2F241E",hairstyle="long",top="#CFA24A",robe=2.1,flare=1.3,bareleg="all",leg="#33343C",hat=widehat("#E6D8B8"),dims=WD)
FAN=dict(skin="#E3B48F",hair="#4A3527",top="#5E7CA8",leg="#6E5B49",hat=basecap("#8E5A48"),dims=AD)
PAPERBOY=dict(skin="#E8B994",hair="#6A4630",top="#E9DDC2",leg="#6E5B49",shorts=1,bareleg="shin",hat=basecap("#7F7461"),dims=KD,extra=None)
AGENT=dict(skin="#DDAA86",hair="#3A2C24",top="#3E4656",leg="#363D4B",hat=fedora("#4A5160"),dims=AD,extra=suit_extra("#7C2F2A"))
# ================================================================== nature
def leaftree(h=8.,seed=0,fruit=14,foliage="#6E8F55",dark="#4F7142",blobs=11,spread=2.6,flat=.78,s=None,fz=1.,trunk=1.):
    """felt avocado tree: clay trunk, clumps of green wool, hanging avocados; origin = foot of the trunk. returns root, foliage list"""
    r=empty("tree");g=np.random.default_rng(seed);b=mat("#7B5A3E","clay",sss=0.,rough=.8,bump=2.5);w=.42*trunk;top=h*.52
    P=[(0,0,-.05),(.06*w,.0,top*.35),(-.14,.05,top*.7),(.05,0,top)];L=[tube(P,[w*1.35,w*.95,w*.74,w*.22],b,"trunk")]
    for k in range(5):a=k*TAU/5+.3;L.append(tube([(0,0,.12),(math.cos(a)*w*1.3,math.sin(a)*w*1.3,.08),(math.cos(a)*w*2.1,math.sin(a)*w*2.1,-.03)],[w*.5,w*.38,w*.12],b))
    for k in range(4):a=k*TAU/4+.6;L.append(tube([(0,0,top*.72),(math.cos(a)*spread*.3,math.sin(a)*spread*.25,top*.95),(math.cos(a)*spread*.55,math.sin(a)*spread*.45,top*1.2)],[w*.5,w*.36,w*.2],b))
    attach(join(L,"trunk"),r);F=[];mm=[mat(foliage,"felt"),mat(dark,"felt"),mat("#83A266","felt")]
    B=[(0,0,h*.74,1.0)]+[(math.cos(a)*spread*.62*q,math.sin(a)*spread*.5*q,h*.66+z,u) for a,q,z,u in((g.uniform(0,TAU) if 0 else k*TAU/(blobs-1)+g.uniform(-.2,.2),g.uniform(.8,1.1),g.uniform(-.5,.9)*h*.12,g.uniform(.62,.85)) for k in range(blobs-1))]
    for i,(x,y,z,u) in enumerate(B):
        rr=spread*.52*u;o=lump(ball((rr,rr*.92,rr*flat),mm[i%3 if i else 0]),rr*.28,1.6/rr,seed+i);fuzz(o,420*fz,.13,.006,lay=.9,seed=i);attach(o,r,T(x,y,z));F.append(o)
        lv=leafcluster(rr,flat,int(26*fz),mm[(i+1)%3],i+seed);attach(lv,o)
    for k in range(fruit):
        x,y,z,u=B[1+k%(len(B)-1)];a=g.uniform(-2.7,-.45);rr=spread*.52*u;v=avocado(.3);attach(v,r,T(x+math.cos(a)*rr*.8,y+math.sin(a)*rr*.95-.1,z-rr*flat*.72-.12)@R(g.uniform(-8,8),g.uniform(-8,8),0));attach(tube([(0,0,.42),(0,0,.95)],.02,b),v)
    return r,F
def leafcluster(r,flat,n,m,seed):
    g=np.random.default_rng(seed+50);V=[];F=[]
    for _ in range(n):
        d=g.normal(size=3);d/=np.linalg.norm(d);p=Vector((d[0]*r,d[1]*r*.92,d[2]*r*flat));q=Vector(d).to_track_quat('Z','Y').to_matrix().to_4x4()@R(g.uniform(35,80),0,g.uniform(0,360));L=r*g.uniform(.22,.34)*min(1.,1.2/r+.4);i=len(V)
        for x,y,z in((0,0,0),(-.28,.35,.05),(-.2,.75,.02),(0,1,-.06),(.2,.75,.02),(.28,.35,.05),(0,.5,-.03)):V.append(p+(q@Vector((x*L,y*L,z*L))))
        F+=[(i,i+6,i+1),(i+1,i+6,i+2),(i+2,i+6,i+3),(i+3,i+6,i+4),(i+4,i+6,i+5),(i+5,i+6,i)]
    return _obj("leaves",V,F,m)
def avocado(s=1.,col="#4C6B38"):
    m=mat(col,"clay",sss=.05,rough=.5,bump=3.,var=.25);o=lump(loft([(-1.0,.05,.05),(-.92,.36,.36),(-.6,.66,.66),(-.2,.72,.72),(.25,.55,.55),(.68,.36,.36),(1.0,.26,.26),(1.14,.12,.12),(1.16,.03,.03)],m,"avo",36,5),.03,3);j=ball((.07,.07,.1),mat("#8A6A45","clay",sss=0.),(0,0,1.18));o=join([o,j],"avocado");o.data.transform(Matrix.Scale(s,4));return o

from kit import *
from parts import mixc,wrinkle,lerp
V3=Vector
def rock(name,seed,sc,tris,col,flat=.75,ang=1.):
    r=random.Random(seed);pr=[ico((0,0,0),sc,col,3)]
    for i in range(5):pr.append(ico((r.uniform(-.5,.5)*sc[0],r.uniform(-.5,.5)*sc[1],r.uniform(-.1,.35)*sc[2]),(sc[0]*r.uniform(.4,.65),sc[1]*r.uniform(.4,.65),sc[2]*r.uniform(.5,.8)),col,2,(r.uniform(0,3),r.uniform(0,3),r.uniform(0,3))))
    off=V3((seed*3.1,seed*1.7,seed))
    cuts=[(V3((r.gauss(0,1),r.gauss(0,1),abs(r.gauss(0,.8))+.1)).normalized(),r.uniform(.62,.86)) for _ in range(9)]
    def d(co,no,k):
        q=co+off;ds,_=noise.voronoi(q*1.15);s=ds[1]-ds[0];v=.17*fbm(q,1.1)+.05*fbm(q,3.3)-.05*max(0,1-s*13);e=co+no*v;w=0
        for n,o in cuts:
            h=e.x/sc[0]*n.x+e.y/sc[1]*n.y+e.z/sc[2]*n.z-o
            if h>0:w=max(w,h*max(sc)/max(.45,no.dot(n)))
        return ang*(v-min(w,.4)*.9+.014*fbm(q,9))
    def pa(co,no,c,k):
        q=co+off;ds,_=noise.voronoi(q*1.15);c=mixc(c,[x*.5 for x in c],max(0,1-(ds[1]-ds[0])*12));c=mixc(c,[min(1,x*1.3) for x in c],max(0,no.z)*.5+.8*fbm(q,2));return c
    build(name,pr,tris,.07*max(sc),1,d,pa,mottle=.2)
def blade(pts,w,col,n=9,tw=0,thick=.012):
    C=spline(pts,n)
    def f(u,v):
        k=min(n-1,int(round(u*(n-1))));c=C[k];d=(C[min(k+1,n-1)]-C[max(k-1,0)]).normalized();s=d.cross(V3((math.cos(tw),math.sin(tw),.2))).normalized();ww=w*(math.sin(min(1,(u*.94+.04))*math.pi)**.6)*(1-.45*u)+.004;q=c+s*((v*2-1)*ww);q.z-=abs(v*2-1)*ww*.35;return q
    return sheet(f,n,3,col,thick)
def card(pts,w,col,n=5,tw=0,droop=.35):
    # a leaf as a single sheet: cheap, seen from both sides
    C=spline(pts,n);bm=bmesh.new();L=[]
    for k,c in enumerate(C):
        u=k/(n-1);d=(C[min(k+1,n-1)]-C[max(k-1,0)]).normalized();s=d.cross(V3((math.cos(tw),math.sin(tw),.2))).normalized();s=s if s.length>.1 else V3((1,0,0));ww=w*(math.sin(min(1,(u*.94+.05))*math.pi)**.6)*(1-.4*u)+(.002 if k<n-1 else 0)
        L.append([bm.verts.new(c-s*ww-V3((0,0,ww*droop))),bm.verts.new(c+s*ww-V3((0,0,ww*droop)))])
    for a,b in zip(L,L[1:]):
        f=bm.faces.new((a[0],b[0],b[1],a[1]));f.normal_update()
        if f.normal.z<0:f.normal_flip()
    return P(bm,hexc(col) if isinstance(col,str) else col)
def props():
    rock('rock1',1,(1,.92,.72),620,'#c9c4bc');rock('rock2',5,(1,.7,.8),560,'#c9c4bc');rock('rock3',9,(.85,1,.55),420,'#c9c4bc',ang=1.3)
    r=random.Random(2);pr=[]
    for i in range(11):
        a=r.uniform(0,TAU);d=r.uniform(.1,1)**.7;s=r.uniform(.09,.26);pr.append(ico((math.cos(a)*d,math.sin(a)*d,s*.4),(s*r.uniform(.9,1.4),s,s*.65),r.choice(['#a49b8f','#8b8580','#b9ab98','#77716e','#c4b9ab']),2,(0,0,a*3)))
    build('pebbles',pr,300,remesh=False,disp=lambda co,no,k:.02*fbm(co,6))
    # moved earth: worm casts, burrows, furrows
    def mound(u,v):
        a=v*TAU;R0=u;h=.42*math.exp(-(u*2.2)**2)+.05*(1-u)*fbm((math.cos(a)*u,math.sin(a)*u,3),4);return (math.cos(a)*R0*(1+.1*math.sin(a*3)),math.sin(a)*R0,h-.05*(u>.96))
    def disc(name,hf,col,tris,pa=None,extra=[]):
        bm=bmesh.new();n=16;m=30;ring=[]
        c=bm.verts.new((0,0,hf(0,0)))
        for i in range(1,n+1):
            u=i/n;ring.append([bm.verts.new((math.cos(a)*u,math.sin(a)*u,hf(math.cos(a)*u,math.sin(a)*u)-(.06 if i==n else 0))) for a in [j*TAU/m for j in range(m)]])
        for j in range(m):bm.faces.new((c,ring[0][j],ring[0][(j+1)%m]))
        for i in range(n-1):
            for j in range(m):bm.faces.new((ring[i][j],ring[i+1][j],ring[i+1][(j+1)%m],ring[i][(j+1)%m]))
        build(name,[P(bm,hexc(col))]+extra,tris,remesh=False,paint=pa,mottle=.2)
    clod=lambda s,n,d0,d1,z=0:[ico((math.cos(a)*d,math.sin(a)*d,z+q*.3),(q*1.2,q,q*.8),'#d6cdc0',1,(a,a,0)) for a,d,q in [(random.Random(s*50+i).uniform(0,TAU),random.Random(s*70+i).uniform(d0,d1),random.Random(s*90+i).uniform(.03,.09)) for i in range(n)]]
    disc('mound',lambda x,y:max(0,.4*math.exp(-(math.hypot(x,y)*2.1)**2)+.07*fbm((x,y,1),3.4)*(1-math.hypot(x,y))),'#d6cdc0',380,extra=clod(1,12,.35,.95))
    def bur(x,y):
        d=math.hypot(x,y);return .26*math.exp(-((d-.42)*4.6)**2)-.3*math.exp(-(d*4.6)**2)+.06*fbm((x,y,5),4)*(1-d)
    disc('burrow',lambda x,y:max(-.25,bur(x,y)),'#d6cdc0',420,lambda co,no,c,k:mixc(c,[.02,.015,.012],1-(co.xy.length-.1)*7) if k==0 else c,clod(2,18,.5,1))
    disc('furrow',lambda x,y:max(0,.22*math.exp(-((y-.12*math.sin(x*4))*5)**2)*(1-x*x)+.05*fbm((x,y*2,9),4)*(1-math.hypot(x,y))),'#d6cdc0',380,extra=clod(3,11,.2,.8))
    # shells and sea floor life
    def scal(u,v):
        a=(v-.5)*2.5;q=u;rib=.045*math.cos(v*TAU*9)*u;return (math.cos(a)*q-.1,math.sin(a)*q*.98,.34*math.sin(u*2.7)*(1-.5*(v*2-1)**2)+rib+.03)
    build('scallop',[sheet(scal,9,37,'#e9b49a',.03),ico((-.12,0,.05),(.12,.26,.06),'#d99b83',2)],380,remesh=False,paint=lambda co,no,c,k:mixc(c,hexc('#fff3e4'),.5+.5*math.sin(math.hypot(co.x+.1,co.y)*17)))
    pr=[]
    for i in range(46):
        t=i/45;a=t*TAU*3.3;q=.5*(1-t)**1.25;s=.42*(1-t)**1.1+.03;pr.append(ico((-.35+1.15*t,math.cos(a)*q*.55,.32+math.sin(a)*q*.55),s,'#d9b98f' if i%6<3 else '#b98a5e',2))
    build('whelk',pr,320,.045,1,lambda co,no,k:.015*math.sin(co.x*40),lambda co,no,c,k:c)
    pr=[ico((0,0,.08),(.3,.3,.14),'#e07a45')]+[tube([(0,0,.1),(.45*math.cos(a),.45*math.sin(a),.12),(math.cos(a+.12),math.sin(a+.12),.03)],[.24,.17,.04],'#e07a45',14,10,.62) for a in [i*TAU/5 for i in range(5)]]
    build('starfish',pr,340,.045,1,lambda co,no,k:.03*max(0,noise.voronoi(co*9)[0][0]*-3+1)*(1 if no.z>0 else 0),lambda co,no,c,k:mixc(c,hexc('#ffe0b0'),max(0,1-noise.voronoi(co*9)[0][0]*3.4)))
    pr=[ico((0,0,.3),(.4,.4,.32),'#4b2b57')]
    for i in range(34):
        z=1-1.35*(i+.5)/34;a=i*2.4;q=math.sqrt(max(0,1-z*z));d=V3((q*math.cos(a),q*math.sin(a),z));pr.append(tube([V3((0,0,.3))+d*.33,V3((0,0,.3))+d*random.Random(i).uniform(.75,1)],[.04,.004],'#7a4a8c',2,3,cap=False))
    build('urchin',pr,340,remesh=False,ao=.5)
    r=random.Random(5);pr=[]
    def branch(p,d,l,w,lv):
        e=p+d*l;m=p.lerp(e,.5)+V3((r.uniform(-.1,.1),r.uniform(-.1,.1),0))*l;pr.append(tube([p,m,e],[w,w*.86,w*.74],'#ffffff',6,7))
        if lv==0:pr.append(ico(e,w*1.05,'#fff8ee',1));return
        for i in range(r.choice([2,3])):
            q=(d+V3((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-.1,.7)))*.85).normalized();branch(e,q,l*r.uniform(.66,.85),w*.74,lv-1)
    for i in range(6):a=i*TAU/6;branch(V3((0,0,0)),V3((math.cos(a),math.sin(a),.75)).normalized(),.38,.12,2)
    build('coral1',pr,900,.05,1,lambda co,no,k:.02*fbm(co,12),lambda co,no,c,k:mixc([.55,.5,.5],[1,1,1],co.length*1.1))
    def brain(co,no,k):s=math.sin(9*(co.x+.55*fbm(co,1.6))+4*fbm(co+V3((3,0,0)),2.2)*2)*math.cos(6*co.y+5*fbm(co,1.9));return .06*math.tanh(s*3)
    build('coral2',[ico((0,0,.12),(.95,.85,.62),'#ffffff',5)],800,remesh=False,disp=brain,paint=lambda co,no,c,k:mixc([.42,.36,.36],[1,1,1],.5+8*brain(co,no,k)),mottle=.05)
    pr=[]
    for i in range(9):
        a=i*2.4;d=.13*math.sqrt(i)*1.7;h=r.uniform(.6,1.1);b=V3((math.cos(a)*d,math.sin(a)*d,0));t=b*1.55+V3((0,0,h));w=r.uniform(.12,.19);pr.append(tube([b,b.lerp(t,.5)+V3((.04,0,0)),t],[w*.75,w*1.0,w*1.15],'#ffffff',9,11,ridge=lambda t:.04*math.sin(t*26)));pr.append(ico(t+V3((0,0,-.0)),(w*.75,w*.75,.05),[.05,.03,.04],1))
    build('sponge',pr,700,.045,1,wrinkle(9,.014))
    pr=[tube([(0,0,0),(0,0,.32)],[.4,.34],'#a4506a',5,16)]
    for i in range(38):
        a=i*2.4;d=.07+.05*math.sqrt(i);x=math.cos(a);y=math.sin(a);h=r.uniform(.4,.62);pr.append(tube([(x*d,y*d,.3),(x*d*1.7,y*d*1.7,.3+h*.6),(x*(d*1.7+.32),y*(d*1.7+.32),.28+h)],[.055,.05,.03],'#f6a9b8',4,4));pr.append(ico((x*(d*1.7+.32),y*(d*1.7+.32),.28+h),.05,'#fff0c8',1))
    build('anemone',pr,800,remesh=False,ao=.7)
    pr=[]
    for i in range(11):
        a=i*2.4;x=math.cos(a)*.16;y=math.sin(a)*.16;L=r.uniform(1.6,2.6);b=r.uniform(.1,.5);pr.append(card([(x,y,0),(x*(1+b),y*(1+b),L*.35),(x*(1.8+b)+.12,y*(1.8+b),L*.7),(x*3.6+.1,y*3.6+.2,L)],.15,'#8a8f35' if i%2 else '#6f7a28',10,a+1.5))
    build('kelp',pr,680,remesh=False,ao=.6,paint=lambda co,no,c,k:mixc([x*.5 for x in c],mixc(c,hexc('#c9b850'),.5),co.z*.5))
    pr=[]
    for i in range(30):
        a=r.uniform(0,TAU);d=r.uniform(0,.35);x=math.cos(a)*d;y=math.sin(a)*d;L=r.uniform(.5,1.05);b=r.uniform(.25,.8);pr.append(card([(x,y,0),(x+math.cos(a)*b*.25,y+math.sin(a)*b*.25,L*.55),(x+math.cos(a)*b*.75,y+math.sin(a)*b*.75,L)],.05,'#ffffff',5,a+1.57))
    build('grass',pr,680,remesh=False,ao=.4,paint=lambda co,no,c,k:mixc([.28,.3,.24],[1,1,.85],co.z*1.2),mottle=.2)
    pr=[]
    for i in range(8):
        a=i*TAU/8+r.uniform(-.2,.2);L=r.uniform(.75,1.05);C=spline([(0,0,.05),(math.cos(a)*L*.45,math.sin(a)*L*.45,.42),(math.cos(a)*L,math.sin(a)*L,.2)],12);pr.append(tube([(0,0,.05),C[6],C[11]],[.022,.008],'#c8c08a',4,3))
        for j in range(1,12):
            for s in(-1,1):
                w=.32*math.sin(j/12*2.8+.3)*(1-.35*j/12);c=C[j];d=V3((-math.sin(a)*s+math.cos(a)*.35,math.cos(a)*s+math.sin(a)*.35,-.1));e=c+d*w;pr.append(card([c,c.lerp(e,.5)+V3((0,0,.03)),e],.055,'#ffffff',3,a+math.pi/2))
    build('fern',pr,1500,remesh=False,ao=.3,paint=lambda co,no,c,k:mixc([.45,.45,.35],c,co.xy.length*1.3),mottle=.2)
    pr=[]
    for f in range(4):
        a=f*1.9;x=math.cos(a)*.42*(f>0);y=math.sin(a)*.42*(f>0);h=.5+.2*(f%2);pr.append(tube([(x*.6,y*.6,0),(x,y,h)],[.018,.014],'#6f8f45',5,4))
        for i in range(6):b=i*TAU/6;pr.append(ico((x+math.cos(b)*.12,y+math.sin(b)*.12,h+.01),(.1,.05,.02),'#ffffff',1,(0,-.25,b)))
        pr.append(ico((x,y,h+.03),(.055,.055,.035),'#f3b52c',1))
    build('flower',pr,380,remesh=False,ao=.2,mottle=.05)
    pr=[]
    for x,y,h,w in((0,0,.8,.36),(.42,.2,.5,.24),(-.3,.36,.4,.2),(.1,-.4,.34,.17)):
        pr+=[tube([(x*.8,y*.8,0),(x,y,h)],[w*.34,w*.24],'#eadfc8',7,9),ico((x,y,h),(w,w,w*.55),'#ffffff',3)]
    build('mush',pr,440,.03,1,lambda co,no,k:.012*fbm(co,9),lambda co,no,c,k:mixc(c,hexc('#fff8e0'),1.0 if (k%2 and noise.voronoi(co*6)[0][0]<.17 and no.z>.1) else 0))
    pr=[tube([(-1,.05,.08),(-.3,-.06,.12),(.4,.05,.1),(1,-.02,.05)],[.1,.085,.06,.02],'#8a6a4c',24,9),tube([(-.2,-.05,.1),(.1,.3,.2),(.35,.55,.12)],[.055,.035,.01],'#8a6a4c',10,7),tube([(.3,.04,.1),(.55,-.2,.16),(.75,-.45,.1)],[.045,.03,.008],'#8a6a4c',10,7)]
    build('twig',pr,240,.03,1,lambda co,no,k:.022*fbm((co.x*.6,co.y*5,co.z*5),2))
    pr=[]
    for i in range(9):
        a=r.uniform(0,TAU);d=r.uniform(.1,.85);x=math.cos(a)*d;y=math.sin(a)*d;b=r.uniform(0,TAU);l=r.uniform(.22,.36);pr.append(blade([(x,y,.03),(x+math.cos(b)*l,y+math.sin(b)*l,.07+r.uniform(0,.05)),(x+math.cos(b)*2*l,y+math.sin(b)*2*l,.03)],l*.62,r.choice(['#b8772f','#8f5423','#c79a45','#6f7a33']),5,b+1.57,.006))
    build('leaves',pr,240,remesh=False,ao=.4,mottle=.25)
    # bones
    pr=[tube([(-.75,0,.12),(0,.03,.14),(.75,0,.12)],[.12,.085,.12],'#e8dcc0',20,12)]+[ico((s*.84,q*.12,.13),(.17,.15,.14),'#efe5cd',2) for s in(-1,1) for q in(-1,1)]
    bp=lambda co,no,c,k:mixc(c,hexc('#8d7449'),1.6*fbm(co,2.4)+.25*(1-co.z*3))
    build('bone',pr,420,.04,2,lambda co,no,k:.012*fbm(co,9),bp)
    pr=[]
    for i in range(6):
        x=-.8+i*.32;h=.62*(1-.12*abs(i-2.2));pr.append(ico((x,0,.12),(.12,.1,.11),'#e8dcc0',2))
        for s in(-1,1):pr.append(tube([(x,s*.05,.13),(x+.05,s*h*.6,h*.55),(x+.13,s*h*.95,h*.4),(x+.2,s*h*.92,.02)],[.055,.05,.042,.02],'#e8dcc0',16,8))
    build('ribs',pr,760,.035,1,lambda co,no,k:.01*fbm(co,8),bp)
    pr=[ico((-.3,0,.4),(.52,.44,.4),'#ece1c8',3),tube([(0,0,.36),(.45,0,.3),(.95,0,.18)],[.34,.24,.13],'#ece1c8',16,14,.75),ico((-.02,.4,.3),(.24,.1,.1),'#e2d4b4',2),ico((-.02,-.4,.3),(.24,.1,.1),'#e2d4b4',2)]
    hole=[V3((.12,.25,.52)),V3((.12,-.25,.52)),V3((.72,.07,.34)),V3((.72,-.07,.34))];hr=[.17,.17,.06,.06]
    def sk(co,no,k):
        d=.012*fbm(co,7)
        for h,q in zip(hole,hr):d-=q*1.1*math.exp(-((co-h).length/q)**4)
        return d
    def skp(co,no,c,k):
        c=bp(co,no,c,k)
        for h,q in zip(hole,hr):c=mixc(c,[.03,.02,.015],1.5*math.exp(-((co-h).length/(q*1.15))**4))
        return c
    for i in range(7):
        for s in(-1,1):pr.append(tube([(.45+.08*i,s*(.2-.014*i),.17),(.46+.08*i,s*(.21-.014*i),.02)],[.03,.008],'#fbf4e2',4,5))
    build('skull',pr,1300,.03,1,sk,skp)
    # tiny animals
    pr=[ico((0,0,.3),(.5,.4,.22),'#d8693c'),ico((.3,.17,.5),.06,'#101010',1),ico((.3,-.17,.5),.06,'#101010',1)]
    for s in(-1,1):
        pr+=[tube([(.3,s*.3,.3),(.62,s*.5,.32),(.86,s*.28,.3)],[.09,.12,.03],'#e98352',8,7)]
        for i in range(3):x=.15-.22*i;pr.append(tube([(x,s*.3,.28),(x-.05,s*.68,.42),(x-.1,s*.95,0)],[.05,.045,.012],'#c55a30',8,5))
    build('crab',pr,320,.035,1)
    pr=[tube([(-.62,0,.2),(-.2,0,.28),(.3,0,.28),(.62,0,.22)],[.06,.17,.2,.05],'#ffb59a',14,9,1,ridge=lambda t:.08*math.sin(t*50))]+[ico((-.75,s*.13,.2),(.17,.09,.03),'#ffcdb5',1) for s in(-1,0,1)]+[tube([(.55,s*.06,.25),(1.0,s*.35,.4)],[.02,.006],'#ffd8c8',5,4) for s in(-1,1)]+[tube([(x,s*.1,.15),(x+.05,s*.24,-.02)],[.02,.008],'#ffcdb5',3,4) for x in(-.2,0,.2,.35) for s in(-1,1)]+[ico((.55,s*.1,.33),.045,'#101010',1) for s in(-1,1)]
    build('shrimp',pr,200,remesh=False,ao=.3)
    pr=[ico((0,0,0),(.55,.17,.24),'#9fc4d8',3),ico((.38,.12,.05),.05,'#101010',1),ico((.38,-.12,.05),.05,'#101010',1)]
    def tl(u,v):return (-.45-.4*u,(v*2-1)*.02,(v*2-1)*(.05+.28*u)*(1-.25*(1-abs(v*2-1))*u))
    pr+=[sheet(tl,6,7,'#86adc4',.012)];
    pr+=[ico((.0,s*.24,-.02),(.12,.12,.02),'#b8d6e4',1,(0,0,-s*.6)) for s in(-1,1)]
    build('fry',pr,150,remesh=False,ao=0,paint=lambda co,no,c,k:mixc(c,hexc('#2c4a66'),(co.z-.03)*4.5) if k==0 else c)
    pr=[ico((-.28,0,.24),(.36,.27,.22),'#3a2413'),ico((.16,0,.22),(.2,.19,.17),'#4a2e18'),ico((.42,0,.2),(.15,.15,.13),'#2a1a0e')]+[tube([(.5,s*.06,.25),(.68,s*.22,.34),(.86,s*.3,.26)],[.018,.008],'#2a1a0e',6,4) for s in(-1,1)]+[tube([(x,s*.12,.2),(x*1.5,s*.4,.34),(x*2.0,s*.62,0)],[.035,.028,.012],'#2a1a0e',7,5) for x in(-.16,.08,.28) for s in(-1,1)]
    build('bug',pr,240,remesh=False,paint=lambda co,no,c,k:mixc(c,hexc('#c8752a'),.8 if (k==0 and abs(co.y)>.02 and noise.voronoi(co*5)[0][0]<.3) else 0),ao=.5)
    pr=[tube([(-.75,0,.06),(-.2,.03,.1),(.4,0,.1),(.72,.02,.12)],[.02,.11,.12,.06],'#c9a27a',14,8,.7)]+[tube([(.6,s*.05,.15),(.78,s*.12,.3)],[.022,.018],'#c9a27a',4,4) for s in(-1,1)]
    for i in range(26):
        t=i/25;a=t*TAU*2.4;q=.27*(1-t)**1.1;pr.append(ico((-.12-math.cos(a)*q,.02+.13*t,.36+math.sin(a)*q),.17*(1-t)**.7+.03,'#8f5c33' if i%4<2 else '#c99a62',2))
    build('snail',pr,300,.035,1)
    def flap(s):
        def f(u,v):
            q=math.sin(min(1,u*.96+.04)*2.75)**.55;return (.02+.3*q*(1-v*1.9)-.12*v*u+.1*u,s*(.05+u*.85),.02+.28*u)
        return sheet(f,8,6,'#ffffff',.008)
    build('moth',[flap(1),flap(-1),ico((0,0,.02),(.32,.06,.06),'#2a1c14',2)],260,remesh=False,ao=0,paint=lambda co,no,c,k:mixc(c,[.04,.03,.03],max(0,(abs(co.y)-.62)*5)+(1 if noise.voronoi(co*4)[0][0]<.13 else 0)) if k<2 else c)
    def bw(s):
        def f(u,v):return (.16-.3*v*(1-.75*u)-.25*u*u,s*(.06+u*1.1),.03+.22*math.sin(u*2.2))
        return sheet(f,9,4,'#ffffff',.01)
    build('bird',[bw(1),bw(-1),tube([(-.55,0,0),(-.2,0,.02),(.25,0,.02),(.48,0,0)],[.03,.09,.09,.015],'#ffffff',10,7)],240,remesh=False,ao=0,paint=lambda co,no,c,k:mixc(c,[.12,.13,.16],(abs(co.y)-.8)*4))
    # tree crown made of leaf clumps
    r=random.Random(12);pr=[ico((0,0,-.05),(.78,.78,.42),[.2,.24,.15],3)]
    for i in range(130):
        z=r.uniform(-.1,1)**1;a=i*2.4;q=math.sqrt(1-z*z);d=V3((q*math.cos(a),q*math.sin(a),z*.8));b=d*r.uniform(.62,.86);t=(d*.55+V3((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-.25,.15)))).normalized();e=b+t*r.uniform(.3,.44)+V3((0,0,-.03));g=r.uniform(.62,1);nrm=math.atan2(t.y,t.x)
        def lf(u,v,b=b,e=e,t=t,d=d,w=r.uniform(.12,.19)):
            c=b.lerp(e,u);s=t.cross(d).normalized();ww=w*math.sin(min(1,u*.93+.05)*math.pi)**.75;q=c+s*((v*2-1)*ww)+d*(.07*math.sin(u*3)-.05*abs(v*2-1));return q
        pr.append(sheet(lf,5,3,[g,g,g*.8],.004))
    build('crown',pr,1900,remesh=False,ao=.7,paint=lambda co,no,c,k:[x*(.42+.75*min(1,max(0,co.length-.45)*1.6)) for x in c],mottle=.15)

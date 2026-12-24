from kit import *
V3=Vector
def lerp(a,b,t):return a+(b-a)*t
def mixc(a,b,t):t=max(0,min(1,t));return [a[i]+(b[i]-a[i])*t for i in range(3)]
FL='#d98a7e';DK=hexc('#2a1416')
def wrinkle(f=7,a=.02):return lambda co,no,k:a*(abs(fbm(co,f))*-1.4+.3)+a*.5*fbm(co,f*2.6)
def rings(ax,f,a):return lambda co,no,k:a*(abs(math.sin(co[ax]*f+1.5*fbm(co,2)))**.6-.6)+a*.7*fbm(co,9)
def collar(r,col=FL,x=0):  # fleshy ring where a part grows out of the skin
    return [ico((x-.02,0,0),(r*.55,r*1.12,r*1.1),col)]+[ico((x+r*.12,math.cos(a)*r*.86,math.sin(a)*r*.86),(r*.3,r*.27,r*.27),col,2) for a in [i*TAU/9 for i in range(9)]]
def parts():
    # --- weapons and mouths
    pr=[tube([(-.1,.1,0),(.3,.2,.02),(.72,.12,.03),(1.02,-.14,0)],[.17,.2,.13,.012],'#8f2633',28,14,.8,ridge=lambda t:.05*math.sin(t*38)*(1-t)),ico((-.02,.08,0),(.2,.22,.22),FL)]
    for t,s in((.25,.15),(.42,.17),(.58,.15),(.74,.11)):
        c=spline([(-.1,.1,0),(.3,.2,.02),(.72,.12,.03),(1.02,-.14,0)],60)[int(t*59)];pr.append(tube([(c.x,c.y-.08,0),(c.x+.04,c.y-.12-s*.6,0),(c.x+.09,c.y-.12-s,0)],[.055,.035,.004],'#f4ead2',8,8))
    build('jaw',pr,520,.022,1,wrinkle(8,.018),lambda co,no,c,k:mixc(c,hexc('#f0d9b0'),(co.x-.72)*3.2) if k==0 else c)
    build('clawBase',[ico((.1,0,0),(.32,.3,.28),'#c25a2e'),ico((-.1,0,0),(.22,.3,.28),FL)]+[ico((.12+.14*math.cos(a),.22*math.sin(a),.2),.07,'#e8a071',1) for a in(0,1.6,3.1,4.6)],360,.035,2,wrinkle(6,.03))
    pr=[tube([(-.06,.02,0),(.35,.2,0),(.85,.16,0),(1.26,-.1,0)],[.17,.25,.17,.012],'#d9652f',30,14,.7)]
    for i in range(6):
        c=spline([(-.06,.02,0),(.35,.2,0),(.85,.16,0),(1.26,-.1,0)],60)[14+i*7];pr.append(ico((c.x,c.y-.19+.018*i,0),(.06,.055,.06),'#f7dcae',1))
    build('clawBlade',pr,460,.026,1,lambda co,no,k:.022*fbm(co,7)+.02*max(0,noise.voronoi(co*7)[0][0]-.25),lambda co,no,c,k:mixc(c,hexc('#3a1712'),(co.x-.98)*4))
    build('prob',collar(.22)+[tube([(0,0,0),(.5,.03,.05),(1.,-.02,.03),(1.52,0,-.03)],[.22,.16,.11,.05],'#c987b8',44,14,1,ridge=lambda t:.13*abs(math.sin(t*34))),ico((1.5,0,-.03),(.1,.1,.1),'#7a2a70',2)],520,.026,1,wrinkle(9,.01))
    build('spike',collar(.34)+[tube([(-.05,0,0),(.55,0,.05),(1.1,0,.05),(1.62,0,-.02)],[.33,.25,.14,.008],'#e9dfc2',46,16,1,ridge=lambda t:.05*math.sin(t*60+2*math.sin(t*9))*(1-t))],560,.026,1,lambda co,no,k:.012*fbm((co.x*.4,co.y*4,co.z*4),3) if k==len(collar(.34)) else .02*fbm(co,8),lambda co,no,c,k:mixc(mixc(c,hexc('#8a6a44'),.75-co.x*.9),hexc('#fffaf0'),(co.x-1.05)*1.6) if co.x>.14 else c)
    build('sting',collar(.22,'#a56bc0')+[ico((.3,0,0),(.34,.27,.26),'#8d4fb0'),tube([(.5,0,0),(.9,0,.07),(1.36,0,0)],[.16,.075,.006],'#2b1730',22,12)],460,.024,1,wrinkle(7,.02),lambda co,no,c,k:mixc(c,hexc('#e8b0ff'),(co.x-1.15)*4))
    sac=lambda col,wart,n,seed:[ico((.3,0,0),(.42,.4,.38),col)]+[ico((.3+.4*math.cos(b)*math.cos(a),.39*math.cos(b)*math.sin(a),.37*math.sin(b)),r,wart,2) for a,b,r in [(random.Random(seed+i).uniform(-2.2,2.2),random.Random(seed*3+i).uniform(-.2,1.4),random.Random(seed*5+i).uniform(.05,.11)) for i in range(n)]]
    build('poison',sac('#7f9a22','#d8f04a',16,3)+[tube([(.6,0,0),(.8,0,.02),(.95,0,.02)],[.16,.11,.13],'#5d6f1a',10,12)],620,.03,2,wrinkle(5,.03))
    build('electro',[tube([(-.05,0,0),(.25,0,0),(.55,0,0),(.82,0,0)],[.3,.42,.36,.05],'#24617f',34,18,.95,ridge=lambda t:.16*abs(math.sin(t*15)))]+[ico((.2+.17*i,.3*s,.24),.07,'#a8f4ff',2) for i in range(3) for s in(-1,1)]+[ico((.85,0,0),.11,'#d8fbff',2)],560,.03,1,wrinkle(7,.012))
    build('spitB',sac('#d29a2a','#ffd978',9,8),440,.032,2,wrinkle(5,.028))
    build('spitT',[tube([(0,0,0),(.4,0,.03),(.8,0,.02),(1.05,0,0)],[.17,.14,.12,.17],'#a8641c',30,14,1,ridge=lambda t:.09*abs(math.sin(t*26))),ico((1.07,0,0),(.035,.1,.1),'#2a0d06',2)],320,.026,1,wrinkle(8,.012))
    build('ink',[ico((.3,0,0),(.4,.38,.36),'#43396a'),tube([(.55,.0,0),(.8,.0,.03),(1.0,0,.02)],[.18,.1,.12],'#6d5c9a',12,12)],420,.03,2,lambda co,no,k:.03*fbm(co,5)+.012*fbm(co,14),lambda co,no,c,k:mixc(c,hexc('#a38fd8'),1.6*(fbm(co,6)-.12)))
    build('jet',[tube([(-.05,0,0),(.3,0,0),(.62,0,0),(.86,0,0),(1.08,0,0)],[.3,.42,.33,.2,.27],'#5f86cf',40,18,.95,ridge=lambda t:.05*abs(math.sin(t*22))),ico((1.1,0,0),(.05,.17,.16),'#101a3a',2)],560,.03,1,wrinkle(6,.02))
    build('sonar',[tube([(0,0,0),(.12,0,.02),(.3,0,.04),(.42,0,.05)],[.14,.22,.38,.47],'#8fb9dd',20,24,.8,cap=True),ico((.42,0,.05),(.06,.36,.28),'#3b5d86',3)]+[tube([(.12,.1*i,.1),(.3,.2*i,.2),(.44,.26*i,.26)],[.02,.03,.03],'#c8e4f7',10,6) for i in(-1.4,-.5,.5,1.4)],520,.03,1,wrinkle(7,.014))
    n=22;pr=[]
    for i in range(n):
        a=i*TAU/n;pr.append(tube([(.02,math.cos(a)*.33,math.sin(a)*.33),(.2,math.cos(a)*.38,math.sin(a)*.38),(.34,math.cos(a)*.27,math.sin(a)*.27)],[.075,.07,.025],'#9fd25f' if i%2 else '#7fae4c',9,7))
    build('filter',pr+[ico((-.02,0,0),(.12,.38,.38),'#6d9a45'),ico((.09,0,0),(.05,.24,.24),'#241106')],640,.028,1,wrinkle(8,.01))
    build('beak',[tube([(-.08,.07,0),(.35,.13,.02),(.75,.08,.02),(1.08,-.12,-.02)],[.22,.24,.15,.01],'#e08a2c',30,14,.8,ridge=lambda t:.02*math.sin(t*50)),ico((-.05,.05,0),(.16,.24,.22),FL)],360,.028,1,wrinkle(9,.01),lambda co,no,c,k:mixc(c,hexc('#4a2410'),(co.x-.78)*3) if k==0 else c)
    build('horn',collar(.3)+[tube([(-.05,0,0),(.45,0,.12),(.95,0,.16),(1.32,0,.05),(1.5,0,-.12)],[.33,.27,.18,.1,.01],'#d8c49a',50,16,1,ridge=lambda t:.1*abs(math.sin(t*36))*(1-t*.8))],560,.027,1,lambda co,no,k:.012*fbm(co,8),lambda co,no,c,k:mixc(mixc(c,hexc('#5e4227'),.6-co.x*.7),hexc('#2d2017'),(co.x-1.15)*2.2) if co.x>.14 else c)
    r=random.Random(4);pr=[ico((0,0,0),(.32,.3,.3),'#7d5a4b')]
    for i in range(16):
        z=1-2*(i+.5)/16;a=i*2.4;q=math.sqrt(1-z*z);d=V3((q*math.cos(a),q*math.sin(a),z));pr.append(tube([d*.24,d*.36,d*.5],[.13,.09,.012],'#e2d3b4',7,8))
    build('club',pr,560,.028,1,wrinkle(8,.012))
    build('spine',[tube([(0,0,0),(.4,0,.03),(.95,0,.02)],[.065,.05,.004],'#efe6cc',14,7),ico((0,0,0),(.09,.1,.1),FL,1)],70,.02,0,None,lambda co,no,c,k:mixc(c,hexc('#5a3a28'),1 if abs(math.sin(co.x*9))<.35 else 0),remesh=False)
    build('airsac',[ico((.36,0,0),(.42,.42,.4),'#bcd9f2',4)],520,.03,1,lambda co,no,k:-.05*abs(math.sin(4*math.atan2(co.y,co.z)))**8+.012*fbm(co,6),lambda co,no,c,k:mixc(c,hexc('#e79aa0'),2.2*(.12-abs(fbm(co,4)))))
    # --- eyes
    pr=[ico((0,0,0),(.33,.33,.33),'#f3efe6',4)]+[ico((math.cos(a)*.3,math.sin(a)*.3,-.1),(.085,.085,.09),'#b9a59a',2) for a in [i*TAU/12 for i in range(12)]]
    build('eye',pr,620,.028,2,lambda co,no,k:0 if k==0 else .02*fbm(co,9),lambda co,no,c,k:mixc(c,hexc('#d2554e'),max(0,1.4*(.1-abs(fbm(co,7))))*4*max(0,1-co.z*2.6)) if k==0 else c,mottle=.03)
    def iris(co,no,c,k):
        q=math.hypot(co.x,co.y)/.2;a=math.atan2(co.y,co.x);f=.75+.35*math.sin(a*17+3*math.sin(a*5))
        return [.004,.004,.006] if q<.5 else mixc([x*f for x in mixc(hexc('#ffc23d'),hexc('#c8641a'),(q-.5)*2.4)],[.02,.012,.01],(q-.86)*8)
    bm=bmesh.new();Q=[.03,.06,.095,.105,.125,.15,.175,.2];m=22;ring=[[bm.verts.new((math.cos(j*TAU/m)*q,math.sin(j*TAU/m)*q,.065*math.sqrt(max(0,1-(q/.215)**2))-.02)) for j in range(m)] for q in Q];c0=bm.verts.new((0,0,.046))
    for j in range(m):
        bm.faces.new((c0,ring[0][j],ring[0][(j+1)%m]))
        for i in range(len(Q)-1):bm.faces.new((ring[i][j],ring[i+1][j],ring[i+1][(j+1)%m],ring[i][(j+1)%m]))
    build('pupil',[P(bm,hexc('#ffffff'))],600,remesh=False,paint=iris,ao=0,mottle=0)
    build('lureBulb',[ico((0,0,0),(.24,.22,.22),'#ffe98a',3)]+[tube([(0,0,0),V3((math.cos(a),math.sin(a),.3))*.3,V3((math.cos(a+.4),math.sin(a+.4),.0))*.44],[.05,.03,.01],'#ffd15a',8,6) for a in [i*TAU/7 for i in range(7)]],420,.026,1)
    build('lureStalk',[tube([(0,0,0),(.4,.05,.06),(.9,-.05,.04),(1.5,0,0)],[.1,.06,.045,.04],'#7d7350',26,8,1,ridge=lambda t:.12*abs(math.sin(t*40)))],200,remesh=False)
    # --- fins, wings, tail
    def fin(u,v):
        w=.09+.3*math.sin(min(1,u*1.12)*2.5)**.8*(1 if u<.9 else 1);a=(v*2-1);x=.02+1.55*u*(1-.17*abs(a)**2.5);return (x,a*w*(1+.05*math.cos(v*TAU*4)*u),.07*math.sin(u*3)*(1-a*a))
    def ray(n,sp):return lambda co,no,k:.022*(abs(math.sin(math.atan2(co.y,co.x+sp)*n))**6)*min(1,co.x*3+.2)
    build('fin',[sheet(fin,30,33,'#74c3b2',.035)],620,disp=ray(24,.5),remesh=False,paint=lambda co,no,c,k:mixc(mixc(c,hexc('#e6fff6'),abs(math.sin(math.atan2(co.y,co.x+.5)*24))**6*.6),hexc('#d98a7e'),.6-co.x*2.2),ao=.4)
    def wing(u,v): # leading edge at +y, scalloped trailing edge
        x=1.62*u;top=.3*math.sin(u*3.0)**.6*(1-.35*u)+.03;bot=-.36*math.sin(min(1,u*1.05)*2.9)**.7*(1-.25*u)-.03;bot*=1-.2*abs(math.sin(u*TAU*1.75));return (x,bot+(top-bot)*v,.1*math.sin(u*3)-.05*math.cos(v*3)*u)
    def wn(co):return min(abs(math.sin(math.atan2(co.y-.2,co.x+.05)*9)),1)
    build('wing',[sheet(wing,34,20,'#c9b6d6',.022),tube([(0,.05,.0),(.5,.33,.09),(1.05,.29,.09),(1.62,.05,.02)],[.07,.05,.035,.008],'#8b6a86',26,8)],760,remesh=False,disp=lambda co,no,k:.012*(1-wn(co))**4 if k==0 else 0,paint=lambda co,no,c,k:mixc(mixc(c,hexc('#8a5a72'),(1-wn(co))**5),hexc('#e79aa0'),.35-co.x) if k==0 else c,ao=.3)
    pr=[]
    for i in range(7):
        a=(i-3)*.2;L=1.0-.05*abs(i-3)
        def fe(u,v,a=a,L=L,i=i):
            w=.13*math.sin(min(1,u*1.02)*2.9)**.7+.015;x=L*u;y=(v*2-1)*w;return (x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a),.012*(i%2)+.02*math.sin(u*3)-.03*(v*2-1)**2)
        pr.append(sheet(fe,16,7,'#d8a848' if i%2 else '#c98f36',.014));pr.append(tube([(0,0,.02),(L*.9*math.cos(a),L*.9*math.sin(a),.05)],[.022,.006],'#fff0cf',6,5))
    build('tailfan',pr,900,remesh=False,paint=lambda co,no,c,k:mixc(c,hexc('#4a2a16'),(math.hypot(co.x,co.y)-.74)*7) if k%2==0 else c,ao=.4)
    def sh(u,v):
        a=(u-.5)*1.72;w=.95*(1-.25*abs(u-.5)**2*4);r=1.16+.1*math.cos((v-.5)*3.1);return (r*math.cos(a)-1,r*math.sin(a),(v-.5)*w)
    def scute(co):a=math.atan2(co.y,co.x+1);return min(abs(math.sin(a*5.4+.5*math.sin(co.z*9))),1)
    build('shell',[sheet(sh,46,24,'#a8875a',.07)],760,disp=lambda co,no,k:.045*scute(co)**.5+.02*math.sin(co.z*40)*.4+.02*fbm(co,6),remesh=False,paint=lambda co,no,c,k:mixc(mixc(hexc('#3f2c1b'),c,scute(co)**.7*1.3),hexc('#e6cf9c'),1.6*fbm(co,3.5)))
    # --- legs, tail, whip
    build('limb',[tube([(0,0,0),(.2,0,0),(.55,0,0),(.85,0,0),(1,0,0)],[.95,1.3,.92,.78,.98],'#e9e2d8',14,12,1),ico((0,0,0),(.12,1.05,1.05),'#d8cdc0',2),ico((1,0,0),(.12,1.02,1.02),'#d8cdc0',2)],220,remesh=False,disp=lambda co,no,k:.08*fbm((co.x*4,co.y,co.z),1.6),ao=.5)
    pr=[ico((-.02,0,.02),(.19,.17,.16),'#e6ded2')]
    for a in(-.6,0,.6):pr+=[tube([(.02,.1*a,0),(.2*math.cos(a),.2*math.sin(a),.03),(.34*math.cos(a),.34*math.sin(a),-.04)],[.08,.065,.05],'#d9cfc1',9,8),tube([(.33*math.cos(a),.33*math.sin(a),-.03),(.47*math.cos(a),.47*math.sin(a),-.1)],[.045,.004],'#2f2620',6,6)]
    build('foot',pr,330,.02,1,wrinkle(14,.008))
    build('nuc',[ico((0,0,0),.42,'#ffffff',4)],420,disp=lambda co,no,k:.05*fbm(co,4)-.05*(1-min(1,vor(co,4)[0]*3)),remesh=False,mottle=.25)
    build('meat',[ico((0,0,0),(.8,.62,.55),'#a11f2c'),ico((.5,.3,.1),(.45,.4,.4),'#b5303a'),ico((-.45,-.3,.05),(.5,.42,.38),'#8c1a26'),ico((.15,-.45,.2),(.36,.3,.26),'#efd6c4'),tube([(-1.,.25,.1),(-.3,.3,.3),(.4,.0,.45)],[.09,.12,.06],'#efe3cf',12,8)],420,.075,1,lambda co,no,k:.09*fbm((co.x,co.y*3,co.z*3),1.6),lambda co,no,c,k:mixc(c,hexc('#f3c9b8'),2.4*(fbm((co.x,co.y*5,co.z*5),1.4)-.2)))
    r=random.Random(9);pr=[ico((0,0,0),.6,[.5,.5,.45],3)]
    for i in range(20):
        z=1-2*(i+.5)/20;a=i*2.4;q=math.sqrt(1-z*z);d=V3((q*math.cos(a),q*math.sin(a),z));pr.append(ico(d*.62,r.uniform(.22,.36),r.choice([[.95,.95,.8],[.72,.8,.66],[1,1,.9]]),2))
    build('plant',pr,520,.075,1,lambda co,no,k:.04*fbm(co,5),lambda co,no,c,k:mixc([.16,.2,.12],c,(co.length-.55)*2.6))

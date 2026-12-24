# skin tiles: height fields made to repeat, displaced on a dense mesh in Blender, normals and cavities baked with Cycles
import bpy,numpy as np,math,sys,os
from scipy.spatial import cKDTree
N=512;rng=np.random.default_rng(3)
g=np.stack(np.meshgrid((np.arange(N)+.5)/N,(np.arange(N)+.5)/N,indexing='xy'),-1)
def nz(beta,lo=1,hi=200,seed=0,ani=(1,1)):
    r=np.random.default_rng(seed);f=np.fft.fftfreq(N)*N;fx,fy=np.meshgrid(f,f);k=np.hypot(fx*ani[0],fy*ani[1]);k[0,0]=1;a=k**-beta*(k>=lo)*(k<=hi);a[0,0]=0
    x=np.fft.ifft2(np.fft.fft2(r.standard_normal((N,N)))*a).real;return x/x.std()
def vor(n,seed,warp=None,k=2,ani=1,jit=1):
    r=np.random.default_rng(seed);p=r.random((n,2));
    for _ in range(3): # relax a little so that cells are even
        t=cKDTree(np.concatenate([p+[i,j] for i in(-1,0,1) for j in(-1,0,1)]));q=np.random.default_rng(1).random((n*40,2));_,i=t.query(q);i%=n;d=(q-p[i]+.5)%1-.5;p=(p+np.stack([np.bincount(i,d[:,a],n)/np.maximum(1,np.bincount(i,minlength=n)) for a in(0,1)],1)*.6*jit)%1
    P=np.concatenate([p+[i,j] for i in(-1,0,1) for j in(-1,0,1)]);u=g if warp is None else g+warp;d,i=cKDTree(P).query(u%1,k=k);return d*math.sqrt(n),i%n
S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
W=lambda s,a:np.stack([nz(2,1,8,s),nz(2,1,8,s+1)],-1)*a
def flesh():
    fold=nz(2.1,2,40,5);w=1-np.abs(nz(1.7,4,60,8,(1,.45)))/1.6;w=np.clip(w,0,1)**5
    d,_=vor(1500,2,W(20,.004));pore=S(.2,.05,d[:,:,0]);d2,_=vor(420,4,W(30,.012));cob=S(0,.5,d2[:,:,1]-d2[:,:,0])
    dv,_=vor(26,7,W(40,.05)+np.stack([nz(1.5,4,40,41),nz(1.5,4,40,42)],-1)*.006);vein=np.exp(-((dv[:,:,1]-dv[:,:,0])/.075)**2);dv,_=vor(110,9,W(44,.03));vein=np.maximum(vein,.6*np.exp(-((dv[:,:,1]-dv[:,:,0])/.09)**2)*S(-.2,.8,nz(2,1,8,60)))
    dw,iw=vor(170,12);wart=S(.34,.08,dw[:,:,0])*(np.random.default_rng(5).random(170)[iw[:,:,0]]>.8)
    h=.16*fold-.5*w+.42*cob-.38*pore+.4*vein+.75*wart+.05*nz(.6,40,256,70)
    pig=S(-1,1.4,nz(1.9,2,60,80))*.75+.25*S(-.4,.9,nz(1.2,10,120,82));return h,pig,vein,.33+.25*cob*0+.3*S(.2,.8,w)+.1*pore+.08*fold,2.1
def scale():
    wp=W(20,.01);d,i=vor(520,3,wp);e=d[:,:,1]-d[:,:,0];r=np.random.default_rng(8).random(520)[i[:,:,0]];sc=S(.0,.34,e);d2,_=vor(3200,5,wp);f=S(0,.45,d2[:,:,1]-d2[:,:,0]);w=np.clip(1-np.abs(nz(1.8,3,40,9))/1.2,0,1)**6
    h=1.1*sc*(.75+.4*r)-.35*(1-np.clip(d[:,:,0]/.6,0,1))*-.4+.16*f*sc-.5*w+.12*nz(2,2,30,11);pig=.35*r+.65*S(-1.1,1.2,nz(1.9,2,40,13));return h,pig,(1-sc)*.5,.5-.22*sc+.3*w,2.2
def down():
    h=np.zeros((N,N));sh=np.zeros((N,N));r=np.random.default_rng(6);yy,xx=np.mgrid[0:N,0:N]
    ang=.5*nz(2,1,4,3)
    for _ in range(2600):
        cx,cy=r.integers(0,N,2);a=ang[cy,cx]+r.normal(0,.18);L=r.uniform(26,44);w=r.uniform(4.5,8);b=int(L)+4;X,Y=np.meshgrid(np.arange(-b,b),np.arange(-b,b));u=(X*math.cos(a)+Y*math.sin(a))/L;v=(-X*math.sin(a)+Y*math.cos(a))/w;m=(np.abs(u)<1)&(np.abs(v)<np.sqrt(np.clip(1-u*u,0,1)))
        z=.5+.5*u-.35*v*v+.05*np.sin((v+u*3)*18);iy=(cy+Y)%N;ix=(cx+X)%N;q=h[iy,ix];zz=z*1.0;t=m&(zz>q);q[t]=zz[t];h[iy,ix]=q;s=sh[iy,ix];s[t]=r.random();sh[iy,ix]=s
    return h*1.5+.1*nz(2,2,30,7),.35*sh+.65*S(-1.,1.2,nz(1.9,2,30,8)),S(.55,.1,h)*.4,.62-.12*h,2.0
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=24
import cv2
def bake(name,h,amp):
    M=N//2*3;hh=np.tile(h,(3,3))[N//2:N//2+2*N,N//2:N//2+2*N];n=2*N # the tile with a half-tile border around it
    xs=(np.arange(n)+.5)/N-1;X,Y=np.meshgrid(xs,xs);V=np.stack([X,Y,hh*amp/100],-1).reshape(-1,3).astype(np.float32);i=np.arange(n*n).reshape(n,n);F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
    me=bpy.data.meshes.new('hi');me.vertices.add(len(V));me.vertices.foreach_set('co',V.ravel());me.loops.add(F.size);me.loops.foreach_set('vertex_index',F.ravel().astype(np.int32));me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype=np.int32));me.update(calc_edges=True);me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));hi=bpy.data.objects.new('hi',me);sc.collection.objects.link(hi)
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,0,.0));lo=bpy.context.object
    if not lo.data.uv_layers:lo.data.uv_layers.new()
    m=bpy.data.materials.new('b');m.use_nodes=True;lo.data.materials.append(m);res={}
    for typ in('NORMAL','AO'):
        im=bpy.data.images.new(name+typ,N,N,float_buffer=True,is_data=True);t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=im;m.node_tree.nodes.active=t
        for o in sc.objects:o.select_set(False)
        hi.select_set(True);lo.select_set(True);bpy.context.view_layer.objects.active=lo
        if sc.world is None:sc.world=bpy.data.worlds.new('w')
        sc.world.light_settings.distance=.03
        bpy.ops.object.bake(type=typ,use_selected_to_active=True,cage_extrusion=.12,max_ray_distance=.3,margin=0);px=np.empty(N*N*4,np.float32);im.pixels.foreach_get(px);res[typ]=px.reshape(N,N,4)
    bpy.data.objects.remove(hi);bpy.data.objects.remove(lo);return res
for name,fn in(('flesh',flesh),('scale',scale),('down',down)):
    h,pig,vein,ro,amp=fn();r=bake(name,h,amp);n=r['NORMAL'][...,:3];ao=r['AO'][...,0];print(name,'n',n.mean((0,1)).round(3),n.std((0,1)).round(3),'ao',ao.min().round(2),ao.mean().round(2),flush=True)
    A=np.stack([np.clip(ao,0,1),n[...,1],n[...,0]],-1);B=np.stack([np.clip(ro,0,1),np.clip(vein,0,1),np.clip(pig,0,1)],-1)  # BGR: file A = nx,ny,cavity; B = pigment,vein,roughness
    np.save(f'skin_{name}.npy',np.concatenate([A,B],-1))
    for k,I in(('a',A),('b',B)):cv2.imwrite(f'skin_{name}_{k}.png',(I*255+.5).astype(np.uint8));cv2.imwrite(f'skin_{name}_{k}.webp',(I*255+.5).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,86 if k=='a' else 72])
    # quick lit look
    nn=n*2-1;L=np.array([.5,.5,.7]);l=np.clip((nn*L).sum(-1),0,1);cv2.imwrite(f'/tmp/shots/skin_{name}.jpg',np.clip((l*ao)[...,None]*np.array([150,170,235])*(.6+.6*pig[...,None])*1.0-vein[...,None]*np.array([40,70,10]),0,255).astype(np.uint8))

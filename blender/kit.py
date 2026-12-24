# small modelling kit on top of Blender: primitives -> voxel remesh -> sculpted noise -> painted vertices -> decimate -> baked AO
import bpy,bmesh,math,random,numpy as np
from mathutils import Vector,Matrix,Euler,noise
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
TAU=math.tau
def reset():bpy.ops.wm.read_factory_settings(use_empty=True)
def hexc(h):h=h.lstrip('#');return tuple((int(h[i:i+2],16)/255)**2.2 for i in(0,2,4))
class P: # primitive: mesh + colour
    def __init__(s,bm,col):s.bm=bm;s.col=hexc(col) if isinstance(col,str) else col
def ico(c,r,col,sub=3,rot=(0,0,0)):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1);r=(r,r,r) if not hasattr(r,'__len__') else r
    bm.transform(Matrix.LocRotScale(Vector(c),Euler(rot),Vector(r)));return P(bm,col)
def spline(pts,n):
    pts=[Vector(p) for p in pts];out=[]
    if len(pts)==2:return [pts[0].lerp(pts[1],i/(n-1)) for i in range(n)]
    q=[pts[0]*2-pts[1]]+pts+[pts[-1]*2-pts[-2]];m=len(pts)-1
    for i in range(n):
        t=i/(n-1)*m;k=min(int(t),m-1);u=t-k;a,b,c,d=q[k:k+4];out.append(.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return out
def tube(pts,rad,col,n=24,seg=14,flat=1,ridge=None,cap=True,up=(0,0,1)):
    # rad: list or f(t); flat: thickness ratio across 'up'
    C=spline(pts,n);bm=bmesh.new();rings=[];rf=rad if callable(rad) else (lambda t,R=rad:float(np.interp(t,np.linspace(0,1,len(R)),R)));U=Vector(up)
    for i,c in enumerate(C):
        t=i/(n-1);d=(C[min(i+1,n-1)]-C[max(i-1,0)]).normalized();s=U.cross(d)
        if s.length<1e-3:s=Vector((0,1,0)).cross(d)
        s.normalize();v=d.cross(s).normalized();r=max(rf(t),.002)*(1+(ridge(t) if ridge else 0))
        rings.append([bm.verts.new(c+s*(math.cos(a)*r)+v*(math.sin(a)*r*flat)) for a in [j*TAU/seg for j in range(seg)]])
    for i in range(n-1):
        for j in range(seg):bm.faces.new((rings[i][j],rings[i][(j+1)%seg],rings[i+1][(j+1)%seg],rings[i+1][j]))
    if cap:bm.faces.new(rings[0][::-1]);bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);return P(bm,col)
def sheet(f,nu,nv,col,thick=.03):
    # f(u,v)->xyz ; closed thin plate
    bm=bmesh.new();G=[[Vector(f(i/(nu-1),j/(nv-1))) for j in range(nv)] for i in range(nu)];T=[];B=[]
    for i in range(nu):
        a=[];b=[]
        for j in range(nv):
            du=G[min(i+1,nu-1)][j]-G[max(i-1,0)][j];dv=G[i][min(j+1,nv-1)]-G[i][max(j-1,0)];n=du.cross(dv);n=n.normalized() if n.length>1e-9 else Vector((0,0,1));e=min(1,4*min(i/(nu-1)+.12,1-i/(nu-1)+.05,j/(nv-1)+.05,1-j/(nv-1)+.05));t=thick*max(.25,e)
            a.append(bm.verts.new(G[i][j]+n*t));b.append(bm.verts.new(G[i][j]-n*t))
        T.append(a);B.append(b)
    for i in range(nu-1):
        for j in range(nv-1):bm.faces.new((T[i][j],T[i+1][j],T[i+1][j+1],T[i][j+1]));bm.faces.new((B[i][j],B[i][j+1],B[i+1][j+1],B[i+1][j]))
    for i in range(nu-1):
        for j in(0,nv-1):
            q=(T[i][j],T[i+1][j],B[i+1][j],B[i][j]);bm.faces.new(q)
    for j in range(nv-1):
        for i in(0,nu-1):bm.faces.new((T[i][j],T[i][j+1],B[i][j+1],B[i][j]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);return P(bm,col)
def mirrorY(p):bm=p.bm.copy();bm.transform(Matrix.Scale(-1,4,Vector((0,1,0))));bmesh.ops.reverse_faces(bm,faces=bm.faces);return P(bm,p.col)
def xf(p,loc=(0,0,0),rot=(0,0,0),sc=1):
    p.bm.transform(Matrix.LocRotScale(Vector(loc),Euler(rot),Vector((sc,sc,sc)) if not hasattr(sc,'__len__') else Vector(sc)));return p
fbm=lambda v,f,o=4:noise.fractal(Vector(v)*f,1.,2.,o,noise_basis='PERLIN_ORIGINAL')
def vor(v,f):d,_=noise.voronoi(Vector(v)*f);return d
def mod(o,t,**k):
    m=o.modifiers.new('m',t)
    for a,b in k.items():setattr(m,a,b)
    with bpy.context.temp_override(object=o,active_object=o,selected_objects=[o]):bpy.ops.object.modifier_apply(modifier=m.name)
OUT={}
def build(name,prims,tris,voxel=.035,smooth=2,disp=None,paint=None,remesh=True,ao=1,mottle=.12,blend=.05,wind=0):
    """disp(co,no,k)->offset along the normal (k: index of the nearest primitive); paint(co,no,col,k)->rgb"""
    sc=bpy.context.scene;me=bpy.data.meshes.new(name);bm=bmesh.new();trees=[]
    for p in prims:
        trees.append(BVHTree.FromBMesh(p.bm));t=bpy.data.meshes.new('t');p.bm.to_mesh(t);bm.from_mesh(t)
    bm.to_mesh(me);bm.free();o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);bpy.context.view_layer.objects.active=o
    if remesh:
        mod(o,'REMESH',mode='VOXEL',voxel_size=voxel,use_smooth_shade=True)
        if smooth:mod(o,'SMOOTH',factor=.5,iterations=smooth)
    else:mod(o,'TRIANGULATE')
    me=o.data;cols=[]
    def near(co):
        ds=[]
        for t in trees:
            h=t.find_nearest(co);ds.append(h[3] if h[3] is not None else 9)
        k=min(range(len(ds)),key=ds.__getitem__);w=[math.exp(-max(0,d-ds[k])/blend) for d in ds];s=sum(w);c=[sum(w[i]*prims[i].col[a] for i in range(len(ds)))/s for a in range(3)];return k,c
    info=[near(v.co) for v in me.vertices]
    if disp:
        N=[v.normal.copy() for v in me.vertices]
        for v,n,(k,_) in zip(me.vertices,N,info):v.co+=n*disp(v.co,n,k)
        me.update()
    n0=len(me.polygons)
    hi=[(v.co.copy(),v.normal.copy()) for v in me.vertices]
    for (co,no),(k,c) in zip(hi,info):
        m=1+mottle*2*fbm(co,5);c=[max(0,min(1,x*m)) for x in c]
        if paint:c=paint(co,no,c,k)
        cols.append(c)
    # cavity: how much geometry is above the surface, gathered with rays
    if ao:
        T=BVHTree.FromPolygons([v.co for v in me.vertices],[p.vertices[:] for p in me.polygons]);size=max(o.dimensions);rnd=random.Random(1);dirs=[Vector((rnd.gauss(0,1),rnd.gauss(0,1),rnd.gauss(0,1))).normalized() for _ in range(20)]
        for i,(co,no) in enumerate(hi):
            h=0
            for d in dirs:
                d=d if d.dot(no)>0 else -d
                if T.ray_cast(co+no*size*.006,d,size*.35)[0]:h+=1
            a=1-ao*.75*(h/20)**.8;cols[i]=[x*a for x in cols[i]]
    kd=KDTree(len(hi))
    for i,(co,_) in enumerate(hi):kd.insert(co,i)
    kd.balance()
    nt=sum(len(p.vertices)-2 for p in me.polygons)
    if nt>tris:mod(o,'DECIMATE',ratio=tris/nt)
    mod(o,'TRIANGULATE');me=o.data
    for p in me.polygons:p.use_smooth=True
    V=np.array([v.co for v in me.vertices],np.float32);Nn=[];C=[]
    for v in me.vertices:
        r=kd.find_n(v.co,4);n=Vector((0,0,0));c=np.zeros(3);w=0
        for co,i,d in r:q=1/(d+1e-3);n+=hi[i][1]*q;c+=np.array(cols[i])*q;w+=q
        n=n.normalized();Nn.append(n if n.dot(v.normal)>.2 else v.normal);C.append(c/w)
    F=np.array([p.vertices[:] for p in me.polygons],np.uint16);C=np.clip(np.array(C),0,1);Nn=np.array(Nn,np.float32)
    at=me.color_attributes.new('Col','FLOAT_COLOR','POINT')
    for i,c in enumerate(C):at.data[i].color=(*c,1)
    OUT[name]=dict(v=V,n=Nn,c=C,f=F,o=o);print(f'{name:10s} {len(V):5d} v {len(F):5d} t',flush=True);return o

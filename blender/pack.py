import pickle,numpy as np,json,zlib,base64,cv2
def oct8(n):
    n=np.nan_to_num(n);n[np.abs(n).sum(1)<1e-4]=(0,0,1);n=n/np.abs(n).sum(1,keepdims=True);x,y,z=n.T;xx=np.where(z<0,(1-np.abs(y))*np.sign(x+1e-9),x);yy=np.where(z<0,(1-np.abs(x))*np.sign(y+1e-9),y);return np.round(np.stack([xx,yy],1)*127).astype(np.int8)
H={};blob=b''
for f in('parts','props'):
    for k,m in pickle.load(open(f+'.pkl','rb')).items():
        lo=m['v'].min(0);sc=np.maximum(m['v'].max(0)-lo,1e-5);q=np.round((m['v']-lo)/sc*65535).astype(np.uint16)
        # vertices in the order the triangles use them packs better
        F=m['f'].astype(int);o=np.unique(F.ravel(),return_index=True);order=o[0][np.argsort(o[1])];inv=np.zeros(len(q),int);inv[order]=np.arange(len(order));F=inv[F]
        q=q[order];n=oct8(m['n'][order]);c=np.round(np.sqrt(np.clip(m['c'][order],0,1))*255).astype(np.uint8)
        d=np.diff(F.ravel(),prepend=0).astype(np.int16)
        P=np.concatenate([q[:,i] for i in range(3)]);P=np.diff(P.astype(np.int32),prepend=0).astype(np.int16)
        lohi=lambda a:np.frombuffer(a.astype('<i2').tobytes(),np.uint8).reshape(-1,2).T.tobytes()
        blob+=lohi(P)+n.T.tobytes()+c.T.tobytes()+lohi(d);H[k]=[len(q),len(F),1 if f=='parts' else 0]+[round(float(x),5) for x in(*lo,*sc)]
z=zlib.compress(blob,9);z=z[2:-4];print(len(blob),len(z))
S={}
for k in('flesh','scale','down'):
    r=np.load(f'skin_{k}.npy');S[k]=[]
    for a,Q in((r[...,:3],70),(r[...,3:],60)):
        ok,b=cv2.imencode('.webp',(a*255+.5).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,Q]);S[k].append(base64.b64encode(b.tobytes()).decode())
js="// models and skin textures made in Blender (sources: blender/)\nconst BLH="+json.dumps(H,separators=(',',':'))+",BLM='"+base64.b64encode(z).decode()+"',\nBLS="+json.dumps(S,separators=(',',':'))+";\n"
open('/home/claude/tp/f01_assets.js','w').write(js);print('js',len(js),{k:[len(x) for x in v] for k,v in S.items()})

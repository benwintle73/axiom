import json,struct,numpy as np,glob,sys
D=sys.argv[1]; W=len(sys.argv)>2
def rd(f):
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; return json.loads(b[20:20+n]),bytearray(b[28+n:])
def A(j,bi,i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; t={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1',5122:'<i2',5120:'i1'}[a['componentType']]; c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; return np.frombuffer(bytes(bi),t,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
def comp(T,m):
    L=np.arange(m)
    while 1:
        q=L[T].min(1); N=L.copy(); [np.minimum.at(N,T[:,k],q) for k in range(3)]; N=N[N]
        if (N==L).all(): return L
        L=N
for f in sorted(glob.glob(D+'/city_*.glb')):
    j,bi=rd(f); P=j['meshes'][0]['primitives'][0]; I=A(j,bi,P['indices'])[:,0].astype(int); X=A(j,bi,P['attributes']['POSITION'])
    _,w=np.unique(np.round(X,4),axis=0,return_inverse=True); w=w.ravel(); T=w[I].reshape(-1,3); L=comp(T,w.max()+1); _,lab=np.unique(L[w],return_inverse=True); k=lab.max()+1
    mn=np.full((k,3),9e9); mx=-mn; np.minimum.at(mn,lab,X); np.maximum.at(mx,lab,X); d=mx-mn; h=np.sort(d[:,[0,2]],1)
    ok=(np.abs(d[:,1]-.144)<.004)&(h[:,0]>.11)&(h[:,1]<.15); ids=np.where(ok)[0]
    if len(ids)<6: continue
    print(f.split('/')[-1],len(ids),(lab==ids[0]).sum(),mn[ids[0]],{q:(j['accessors'][i]['componentType'],j['accessors'][i]['type']) for q,i in P['attributes'].items()},len(j['bufferViews']))
    C=A(j,bi,P['attributes']['COLOR_0']); U=A(j,bi,P['attributes']['TEXCOORD_0']); N=A(j,bi,P['attributes']['NORMAL'])
    print(' y',np.unique(np.round(mn[ids,1],1),return_counts=True),'x',np.unique(np.round(mn[ids,0]),return_counts=True)); q=lab==ids[3]; print(' col',C[q].min(0),C[q].max(0),'uv',U[q].min(0),U[q].max(0),'verts',np.unique(np.bincount(lab)[ids],return_counts=True))
    if not W: continue
    ids=[i for i in ids if mn[i,1]>.95]; kill=np.isin(lab,ids); keep=~kill; R=np.random.default_rng(5)
    a=np.linspace(0,2*np.pi,25); t=np.linspace(0,np.pi,15); aa,tt=np.meshgrid(a,t); r=np.sin(tt)*(1+.06*np.sin(tt)); y=-np.cos(tt); y=y-.34*np.exp(-(r/.26)**2)*(y>0)+.16*np.exp(-(r/.22)**2)*(y<0)
    B=np.stack([r*np.cos(aa),y,r*np.sin(aa)],-1); du=np.gradient(B,axis=1); du[:,0]=du[:,-1]=(B[:,1]-B[:,-2])/2; dv=np.gradient(B,axis=0); n=np.cross(dv,du); n[0]=[0,-1,0]; n[-1]=[0,1,0]; n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9
    if (n*B).sum(-1)[7].mean()<0: n[1:-1]*=-1
    q=np.arange(14)[:,None]*25+np.arange(24)[None]; q=q.ravel(); F=np.r_[np.c_[q,q+25,q+1],np.c_[q+1,q+25,q+26]]; fb=B.reshape(-1,3); fn=np.cross(fb[F[:,1]]-fb[F[:,0]],fb[F[:,2]]-fb[F[:,0]])
    if (fn*fb[F].mean(1)).sum(1).mean()<0: F=F[:,::-1]
    # which way round the piece itself winds
    s0=np.cross(X[I[1::3]]-X[I[0::3]],X[I[2::3]]-X[I[0::3]]); 
    if (s0*N[I[0::3]]).sum(1).mean()<0: F=F[:,::-1]
    re=np.cumsum(keep)-1; tk=keep[I.reshape(-1,3)].all(1); I2=[re[I.reshape(-1,3)[tk]]]; XX,NN,UU,CC=[X[keep]],[N[keep]],[U[keep]],[C[keep]]; o=keep.sum()
    for i in ids:
        q=lab==i; c=(mn[i]+mx[i])/2; e=.072*R.uniform(.93,1.06); an=R.uniform(0,6.28); ti=R.normal(0,.28,2); Ry=np.array([[np.cos(an),0,np.sin(an)],[0,1,0],[-np.sin(an),0,np.cos(an)]]); Rx=np.array([[1,0,0],[0,np.cos(ti[0]),-np.sin(ti[0])],[0,np.sin(ti[0]),np.cos(ti[0])]]); Rz=np.array([[np.cos(ti[1]),-np.sin(ti[1]),0],[np.sin(ti[1]),np.cos(ti[1]),0],[0,0,1]]); M=Rz@Rx@Ry
        XX.append((fb*[1,.93,1]@M.T*e+c).astype('f4')); NN.append((n.reshape(-1,3)@M.T).astype('f4')); u0,u1=U[q].min(0),U[q].max(0); UU.append((u0+(u1-u0)*np.c_[aa.ravel()/6.2832,tt.ravel()/np.pi]).astype('f4'))
        col=C[q].mean(0); blush=np.clip(.5+.5*np.cos(aa.ravel()+an)*np.sin(tt.ravel()),0,1)[:,None]; cc=np.tile(col,(len(fb),1)); tone=R.uniform(.72,1.1); cc[:,:3]*=tone*(.78+.3*blush); cc[:,1:2]*=1+.25*(1-blush)*R.uniform(0,1); hole=np.exp(-(r.ravel()/.2)**2)[:,None]; cc[:,:3]*=1-.55*hole; near=((B.reshape(-1,3)@M.T*.07)[:,None]-(X[q]-c)[None]); cc[:,3]=C[q][(near**2).sum(-1).argmin(1),3]; CC.append(np.clip(cc,0,1).astype('f4')); I2.append(F+o); o+=len(fb)
    out={'POSITION':np.concatenate(XX),'NORMAL':np.concatenate(NN),'TEXCOORD_0':np.concatenate(UU),'COLOR_0':np.concatenate(CC)}; idx=np.concatenate(I2).astype('<u4').ravel(); assert idx.max()<o
    bb=b''; bv=[]
    for k2,v in out.items(): ac=j['accessors'][P['attributes'][k2]]; ac.update(count=len(v),byteOffset=0,bufferView=len(bv)); bv.append({'buffer':0,'byteOffset':len(bb),'byteLength':v.nbytes,'target':34962}); bb+=v.astype('<f4').tobytes(); (k2=='POSITION') and ac.update(min=v.min(0).tolist(),max=v.max(0).tolist())
    ac=j['accessors'][P['indices']]; ac.update(count=len(idx),byteOffset=0,componentType=5125,bufferView=len(bv)); bv.append({'buffer':0,'byteOffset':len(bb),'byteLength':idx.nbytes,'target':34963}); bb+=idx.tobytes(); j['bufferViews']=bv; j['buffers']=[{'byteLength':len(bb)}]
    js=json.dumps(j).encode(); js+=b' '*(-len(js)%4); open(f,'wb').write(b'glTF'+struct.pack('<III',2,28+len(js)+len(bb),len(js))+b'JSON'+js+struct.pack('<I',len(bb))+b'BIN\0'+bb); print(' wrote',len(ids),len(idx)//3)

struct F_ { float H(float2 p){ p=frac(p*float2(.1031,.1137)+.07); p+=dot(p,p.yx+33.33); return frac((p.x+p.y)*p.x*7.3); } float3 Fire(float q){ return float3(1.7,.42,.05)*smoothstep(0,.5,q)+float3(1.6,1,.26)*smoothstep(.5,1.1,q)*q; } float2 At(float2 c,float3 x){ float2 a=.5+(x.xy/float2(4.2,3.2)-.5)*4.6/(4.6+x.z); float2 u=(c+clamp(a,.004,.996))*.25; return float2(u.x,1-u.y); } }; F_ F;
#define NZ(u) Texture2DSampleLevel(Noi,NoiSampler,(u),0)
float3 k=VC; float3 cyP=float3(WP.x,WP.z,WP.y)*.01, cyN=float3(WN.x,WN.z,WN.y), cp=float3(CP.x,CP.z,CP.y)*.01;
float2 id=floor(uv)+floor(VA*255+.5)*3.17, f=frac(uv); float h1=F.H(id+1.7),h2=F.H(id*1.31+9.2),h3=F.H(id*1.73+4.4),h4=F.H(id*2.11+7.9);
float3 Nn=normalize(cyN), T=normalize(cross(float3(0,1,0),Nn)), V=cyP-cp; float dist=length(V); V/=dist;
float3 R=float3(4.2,3.2,4.6), d=float3(dot(V,T),V.y,max(-dot(V,Nn),.02)), p=float3(f*R.xy,0);
float3 t3=(lerp(0.0.xxx,R,step(0.0.xxx,d))-p)/(d+sign(d)*1e-4+1e-6); float t=min(t3.x,min(t3.y,t3.z)); float3 q=clamp(p+d*t,0.0.xxx,R);
float fire=step(h1,k.r), burnt=max(fire,step(h1,k.r*1.8)), lit=step(h2,k.g), tile=cyP.y<5.3?6+floor(h3*7):floor(h3*6); if(k.b*h4*2>.75) tile=13+step(.5,h3);
if(cyP.y>OutCut.x&&cyP.x>OutBox.x&&cyP.x<OutBox.z&&cyP.z>OutBox.y&&cyP.z<OutBox.w) lit*=cyP.y<OutCut.x+1.7?step(.5,frac(cyT*9+h1))*.6:0;
tile=lerp(tile,15,burnt); lit*=1-burnt; float2 co=float2(fmod(tile,4),3-floor(tile*.25)), gx=ddx(uv)*.25, gy=ddy(uv)*.25;
if(dist<60){ float a=0,b=0; for(int i=1;i<=20;i++){ b=t*i/20.; float3 x=p+d*b; float z=x.z/R.z, s=Texture2DSampleLevel(Dep,DepSampler,F.At(co,x),0).r; if(s<z-.012&&s>z-.16){ for(int j=0;j<6;j++){ float m=(a+b)*.5; float3 y=p+d*m; if(Texture2DSampleLevel(Dep,DepSampler,F.At(co,y),0).r<y.z/R.z-.004) b=m; else a=m; } q=p+d*b; break; } a=b; } }
float3 n=q/R, c=Rooms.SampleGrad(RoomsSampler,F.At(co,q),gx,gy).rgb; float deep=n.z, fl=.72+.4*NZ(float2(cyT*.37+h2*7,h1)).r+.18*NZ(float2(cyT*1.9,h3)).g;
float3 warm=lerp(float3(1.25,.93,.62),float3(1.05,1.06,1.08),step(.7,h4)), o=c*float3(.022,.026,.038)*(1-.5*deep); o+=c*lit*warm*.50; float red=step(.93,h4)*(1-lit)*(1-burnt); o+=c*red*float3(.9,.05,.02);
if(burnt>.5){ float2 w=float2(q.x*.22+h2*5,q.y*.13-cyT*.42); float a=NZ(w).r*.65+NZ(w*2.7-float2(0,cyT*.5)).g*.5, tall=.35+.75*h3; float fm=smoothstep(0,.55,a-n.y/tall*.75+.08)*lerp(.35,1,deep); float2 w2=float2(p.x*.3+h4*3,p.y*.16-cyT*.55); float nr=NZ(w2).r*.6+NZ(w2*2.3).g*.5; fm=max(fm,smoothstep(.1,.7,nr-f.y*1.5+.12)*.9);
 o+=fire*((c+.06)*float3(3.4,.86,.13)*fl*(1.25-.85*n.y)+F.Fire(fm)*.85)+(1-fire)*(c+.02)*float3(1.2,.24,.04)*smoothstep(.8,.1,n.y)*fl; }
float bl=step(h4,.30)*(1-burnt), edge=1-(.25+.6*h2); if(bl>.5&&f.y>edge) o=float3(.50,.47,.42)*(.02+lit*.34)*(.8+.2*step(.5,frac(f.y*26)));
float2 g=h2>.5?f:float2(1-f.x,f.y); g=h3>.5?g:g.yx; g=clamp(g,.004,.996); float3 s=Texture2DSampleLevel(Shat,ShatSampler,float2(g.x,1-g.y),0).rgb; float br=k.b*(.35+h1*1.1)+burnt*.35; br*=step(h4*.9,k.b*1.6+burnt);
Hole=br>.02?smoothstep(.015,-.015,s.g-br):0; Crack=br>.02?s.r*(1-Hole)*smoothstep(br+.55,br,s.g):0; float dirt=smoothstep(.45,1,s.b)*.3+burnt*.35*(1-Hole);
return (o*lerp(.82-dirt,1,Hole)+Crack*(o*1.4+.015))*Glow;

from musik import *
D=10.6;X=lambda t:t*2.8/2.1 if t<2.06 else t+.7
class V(Satz):
  def n(s,c,t,d,p,v):Satz.n(s,c,X(t),d*(1.3 if t<2.06 else 1),p,v)
  def cc(s,c,q):Satz.cc(s,c,[(X(a),b) for a,b in q])
s=V();ta=s.spur(116,127,64,70);tb=s.spur(116,115,44,70);ti=s.spur(47,120,74,70);st=s.spur(48,96,48,50);ce=s.spur(42,110,76,45);kb=s.spur(43,112,60,45);ch=s.spur(52,112,64,80);br=s.spur(61,92,80,70);tu=s.spur(58,105,56,60);oh=s.spur(55,92,64,80);gl=s.spur(14,88,64,90);ho=s.spur(60,98,40,75)
b=.2625
for i in range(8):
  t=i*b;v=60+i*7;p=[38,38,45,38,41,45,50,53][i];s.n(ce,t,.18,p,v);s.n(ce,t+b/2,.1,38,v-20);s.n(kb,t,.2,26,v)
  s.n(ta,t,.6,38 if i%4==0 else 43,[104,60,80,66][i%4]+i*3)
  if i>3:s.n(tb,t+b/2,.4,45,66+i*5)
for i in range(14):s.n(ti,1.05+i*.075,.1,38,40+i*5)
s.cc(ch,[(0,40),(2.05,127),(2.15,127)])
for p in(50,57,62,65,69):s.n(ch,.05,1.95,p,84)
def schlag(t,v=127):
  for c,p in((ta,36),(ta,41),(tb,33),(ti,38),(ti,26),(oh,50),(tu,26),(tu,38)):s.n(c,t,.5,p,v)
schlag(2.1)
for i in range(8):s.n(ce,3.7+i*.125,.1,38 if i%2==0 else 41,38+i*7) # schleicht sich an
for k,(ba,ak,me) in enumerate(((38,(50,57,62,65),[(0,69,.5),(.5,65,.3)]),(33,(49,57,61,64),[(0,69,.4),(.4,73,.4)]))):
  t=4.7+.8*k
  for p in ak:s.n(ch,t,.82,p,114);s.n(st,t,.8,p,90)
  for c in(kb,tu):s.n(c,t,.75,ba-(12 if c==kb else 0),110)
  s.n(ho,t,.75,ba+12,104)
  for o,p,d in me:s.n(br,t+o,d*.95,p,110);s.n(ho,t+o,d*.95,p-12,106)
  for j in range(8):s.n(ce,t+j*.1,.08,ba+(12 if j%4 in(1,2) else 0),98 if j%2==0 else 74)
  for o,v,p in((0,124,36),(.2,68,43),(.4,106,41),(.6,90,43),(.7,96,45)):s.n(ta,t+o,.5,p,v)
  s.n(ti,t,.6,ba if ba>=36 else ba+12,102)
s.n(oh,4.7,.4,50,94)
for i in range(8):s.n(ti,5.7+i*.075,.1,38,58+i*8)
schlag(6.3);s.cc(ch,[(6.3,127),(7.4,96),(9.2,30)])
for p in(38,50,57,62,65,69):s.n(ch,6.3,2.9,p,112)
for c,p,v in((kb,26,110),(ho,50,92),(ho,57,88),(br,62,70),(st,50,70),(st,62,66)):s.n(c,6.3,1.9,p,v)
s.n(gl,6.3,3,62,84)
for t,v in((8.3,100),(8.6,108),(8.9,127)): # Erkennungszeichen: drei Schläge
  s.n(ta,t,.9,36,v);s.n(tb,t,.9,33,v);s.n(ti,t,.9,38,v-8)
x=s.wav('mus4');n=int(D*SR);x=np.pad(x,((0,max(0,n-len(x))),(0,0)))[:n];t=np.arange(n)/SR
g=1-np.clip((t-3.2)/.25,0,1)*np.clip((4.42-t)/.05,0,1);x*=g[:,None];x/=np.percentile(np.abs(x),99.8)
e=np.zeros((n,2))
def add(at,y,pan=0.):
  a=int(X(at)*SR);k=min(n-a,len(y));e[a:a+k,0]+=y[:k]*(1-max(0,pan));e[a:a+k,1]+=y[:k]*(1+min(0,pan))
add(2.1,boom(.95));add(4.7,boom(.55,1.));add(6.3,boom(1.,2.));add(8.9,boom(.6,.9))
add(2.9,schritt(.75));add(2.93,papier(.55),-.25);add(3.25,papier(.28,.3),.25);add(2.35,papier(.3,.3),.2);add(4.7,schritt(.6))
L=int(1.5*SR);ir=np.stack([R.normal(size=L)*np.exp(-np.arange(L)/SR*4.2) for _ in(0,1)],1);ir=np.stack([bp(ir[:,c],250,5200) for c in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
for c in(0,1):e[:,c]+=.38*fftconvolve(e[:,c],ir[:,c])[:n]
w=wave.open('material/stimme.wav');q=np.frombuffer(w.readframes(-1),'<i2')/32768;vo=np.zeros(n)
for a,b,at in((.0,1.05,.2),(1.26,2.72,1.3),(3.02,3.96,3.78),(4.28,5.9,7.5)):
  z=q[int(a*SR):int(b*SR)].copy();f=int(.02*SR);z[:f]*=np.linspace(0,1,f);z[-f:]*=np.linspace(1,0,f);i=int(at*SR);vo[i:i+len(z)]+=z[:n-i]
vo/=np.abs(vo).max()
h=np.sqrt(np.convolve(vo**2,np.ones(7200)/7200,'same'));du=1-.30*np.clip(np.convolve(h/.05,np.ones(4800)/4800,'same'),0,1)
y=(.8*x+e)*du[:,None];y=np.tanh(y*1.15);y/=np.abs(y).max()
hv=np.stack([fftconvolve(vo,ir[:,c])[:n] for c in(0,1)],1);y=.95*y+.80*vo[:,None]+.10*hv
y*=np.clip((D-t)/.35,0,1)[:,None];y=np.tanh(y*1.05);y/=np.abs(y).max()*1.06;schreib(y,'material/ton_roh.wav')
for a,b in((.2,1.2),(1.3,2.7),(3.8,4.6),(7.5,8.9)):
  i,j=int(a*SR),int(b*SR);print('Stimme/Musik dB',round(20*np.log10(np.sqrt((vo[i:j]**2).mean())*.80/np.sqrt(((.95*np.tanh((.8*x+e)*du[:,None]*1.15))[i:j]**2).mean())),1))

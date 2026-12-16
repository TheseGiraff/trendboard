"""Echte Samples (FluidR3, MIT) per MIDI, dazu Bass-Schläge, Schritte, Papier."""
import mido,subprocess,numpy as np,wave
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000
class Satz:
  def __init__(s):s.ev=[];s.k={}
  def spur(s,prog,vol=100,pan=64,hall=60):
    c=[x for x in range(16) if x!=9][len(s.k)];s.k[c]=1;s.ev+=[(0,0,mido.Message('program_change',channel=c,program=prog))]+[(0,0,mido.Message('control_change',channel=c,control=a,value=b)) for a,b in((7,vol),(10,pan),(91,hall))];return c
  def n(s,c,t,d,p,v):
    r=np.random.default_rng(int(t*1000)+p);t=max(0,t+r.normal(0,.006));v=int(np.clip(v+r.normal(0,4),1,127))
    s.ev+=[(t,2,mido.Message('note_on',channel=c,note=p,velocity=v)),(t+d,1,mido.Message('note_off',channel=c,note=p))]
  def cc(s,c,pts):
    for (a,x),(b,y) in zip(pts,pts[1:]):
      for k in range(int((b-a)/.04)+1):q=min(1,k*.04/(b-a));s.ev.append((a+q*(b-a),0,mido.Message('control_change',channel=c,control=11,value=int(x+(y-x)*q))))
  def wav(s,name):
    m=mido.MidiFile(ticks_per_beat=1000);tr=mido.MidiTrack();m.tracks.append(tr);tr.append(mido.MetaMessage('set_tempo',tempo=1000000));l=0
    for t,_,e in sorted(s.ev,key=lambda e:(e[0],e[1])):k=int(t*1000);tr.append(e.copy(time=k-l));l=k
    tr.append(mido.MetaMessage('end_of_track',time=5000));m.save(name+'.mid')
    subprocess.run(['fluidsynth','-ni','-q','-g','.5','-r',str(SR),'-R','1','-C','0','-F',name+'.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',name+'.mid'],check=True,capture_output=True)
    w=wave.open(name+'.wav');x=np.frombuffer(w.readframes(-1),'<i2').reshape(-1,2).astype(float)/32768;return x
R=np.random.default_rng(5)
def bp(x,a,b):return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def boom(a=1.,d=1.6):
  u=np.arange(int(d*SR))/SR;ph=2*np.pi*(36*u+40*(1-np.exp(-u*18))/18);return a*np.tanh(1.6*np.sin(ph)*np.exp(-u*2.6)+bp(R.normal(size=len(u)),60,900)*np.exp(-u*22)*2.2)
def schritt(a=.5):
  u=np.arange(int(.45*SR))/SR;x=R.normal(size=len(u));y=bp(x,70,260)*np.exp(-u*28)*5+bp(x,900,3200)*(np.exp(-u*60)+.5*np.exp(-np.abs(u-.085)*70))*.9
  return a*y
def papier(a=.2,d=.38):
  u=np.arange(int(d*SR))/SR;x=bp(R.normal(size=len(u)),1800,8500);k=np.interp(u,np.linspace(0,d,48),R.random(48)**3.5);return a*x*k*np.sin(np.pi*np.clip(u/d,0,1))*3
def einkauf(D=13.4):
  s=Satz();ta=s.spur(116,127,64,70);tb=s.spur(116,115,44,70);ti=s.spur(47,120,74,70);st=s.spur(48,96,48,50);ce=s.spur(42,110,76,45);kb=s.spur(43,112,60,45);ch=s.spur(52,112,64,80);br=s.spur(61,92,80,70);tu=s.spur(58,105,56,60);oh=s.spur(55,92,64,80);gl=s.spur(14,88,64,90);ho=s.spur(60,98,40,75)
  b=.25 # Sechzehntel-Puls: 120 bpm, Achtel
  for i in range(12):      # Aufbau 0..3 s
    t=i*b;v=52+i*5;p=[38,38,45,38,41,38,45,38,38,41,45,50][i]
    for c in(ce,):s.n(c,t,.17,p,v);s.n(c,t+.125,.1,38,v-22)
    s.n(kb,t,.2,26,v)
    s.n(ta,t,.6,38 if i%4==0 else 43,[100,56,74,60][i%4]+i*2)
    if i>7:s.n(tb,t+.125,.4,45,66+i*4)
  for i in range(16):s.n(ti,1.8+i*.075,.1,38,34+i*5)
  s.cc(ch,[(0,20),(2.95,125),(3.05,127)])
  for p in(50,57,62):s.n(ch,.1,2.75,p,78)
  for p in(65,69):s.n(ch,1.5,1.35,p,84)
  def schlag(t,v=127):
    for c,p in((ta,36),(ta,41),(tb,33),(ti,38),(ti,26),(oh,50),(tu,26),(tu,38)):s.n(c,t,.5,p,v)
  schlag(3.0)
  # Thema 5.6: Dm | B | C | Dm , je .9 s
  for k,(ba,ak,me) in enumerate(((38,(50,57,62,65),[(0,69,.6),(.6,65,.3)]),(34,(50,58,62,65),[(0,70,.45),(.45,69,.45)]),(36,(48,55,60,64),[(0,67,.6),(.6,64,.3)]),(33,(49,57,61,64),[(0,69,.45),(.45,73,.45)]))):
    t=5.6+.9*k
    for p in ak:s.n(ch,t,.93,p,112);s.n(st,t,.9,p,88)
    for c in(kb,tu):s.n(c,t,.85,ba-(12 if c==kb else 0),108)
    s.n(ho,t,.85,ba+12,104)
    for o,p,d in me:
      s.n(br,t+o,d*.95,p,108);s.n(ho,t+o,d*.95,p-12,106)
    for j in range(8):s.n(ce,t+j*.1125,.09,ba+(12 if j%4 in(1,2) else 0),96 if j%2==0 else 72)
    for o,v,p in((0,122,36),(.225,66,43),(.45,104,41),(.675,86,43),(.7875,92,45)):s.n(ta,t+o,.5,p,v)
    s.n(tb,t+.3375,.3,48,62);s.n(ti,t,.6,ba if ba>=36 else ba+12,100)
  s.n(oh,5.6,.4,50,92)
  for i in range(8):s.n(ti,8.6+i*.075,.1,38,58+i*8)
  schlag(9.2)
  s.cc(ch,[(9.2,127),(10.4,96),(12.8,20)])
  for p in(38,50,57,62,65,69):s.n(ch,9.2,3.5,p,112)
  for c,p,v in((kb,26,110),(ho,50,92),(ho,57,88),(br,62,70),(st,50,70),(st,62,66)):s.n(c,9.2,2.2,p,v)
  s.n(gl,9.2,3.5,62,84);s.n(gl,11.0,2.2,62,58)
  for t,v in((11.0,70),):s.n(ta,t,1,36,v)
  x=s.wav('mus');n=int(D*SR);x=np.pad(x,((0,max(0,n-len(x))),(0,0)))[:n];t=np.arange(n)/SR
  g=np.ones(n)
  for a,e in((3.75,5.57),):g*=1-np.clip((t-a)/.5,0,1)*np.clip((e-t)/.02,0,1)
  x*=g[:,None];x/=np.percentile(np.abs(x),99.8)
  e=np.zeros((n,2))
  def add(at,y,pan=0.):
    a=int(at*SR);k=min(n-a,len(y));e[a:a+k,0]+=y[:k]*(1-max(0,pan));e[a:a+k,1]+=y[:k]*(1+min(0,pan))
  add(3.0,boom(.95));add(5.6,boom(.5,1.));add(9.2,boom(1.,2.2))
  for at,p in((3.9,-.25),(4.75,.25)):add(at,schritt(.62),p);add(at+.02,papier(.5),-p);add(at+.3,papier(.22,.3),p)
  add(5.3,papier(.3,.25))
  L=int(1.5*SR);ir=np.stack([R.normal(size=L)*np.exp(-np.arange(L)/SR*4.2) for _ in(0,1)],1);ir=np.stack([bp(ir[:,c],250,5200) for c in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
  for c in(0,1):e[:,c]+=.38*fftconvolve(e[:,c],ir[:,c])[:n]
  y=.8*x+e;y*=np.clip((D-t)/.7,0,1)[:,None];y=np.tanh(y*1.15);y/=np.abs(y).max()*1.06
  return y
def schreib(y,name):
  w=wave.open(name,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((y*32767).astype('<i2').tobytes())
if __name__=='__main__':
  y=einkauf();schreib(y,'m2.wav');print([round(float(np.sqrt((y[i:i+12000]**2).mean())),2) for i in range(0,len(y),12000)])

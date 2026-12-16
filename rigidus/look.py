"""Rigidus-Look: Dreck, Rauch, Glut, Handkamera, eingebrannte Schrift, Trommeln."""
import cv2,numpy as np,subprocess,wave
from PIL import Image,ImageDraw,ImageFont
W,H,F=1080,1920,30
G=(255,196,104);WH=(240,228,206);GR=(170,150,120)
rg=np.random.default_rng(76)
def wolke(w,h,o=6,s=0):
  r=np.random.default_rng(s);a=np.zeros((h,w),np.float32);k=1.
  for i in range(o):
    n=3*2**i;g=r.random((n,n),np.float32);mx,my=np.meshgrid(np.arange(w,dtype=np.float32)*n/w,np.arange(h,dtype=np.float32)*n/h)
    a+=k*cv2.remap(g,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP);k*=.55
  return cv2.normalize(a,None,0,1,cv2.NORM_MINMAX)
def lade(p):
  a=cv2.imread(p).astype(np.float32)/255
  l=cv2.GaussianBlur(a,(0,0),28);a=np.clip(a+.42*(a-l),0,1)          # Struktur
  l=cv2.GaussianBlur(a,(0,0),2.2);a=np.clip(a+.18*(a-l),0,1)
  y=(a@np.float32([.114,.587,.299]))[...,None];a=y+(a-y)*.78           # entsättigen
  a=np.clip(a,0,1)**1.22;y=y**1.2
  a=a*(1-y*.16)+y*.16*np.float32([.55,.85,1.1])+(1-y)**3*np.float32([.030,.018,.006]) # kalte Schatten, warme Lichter
  return (np.clip(a*1.02,0,1)*255).astype(np.uint8)
R1=(wolke(W,H,6,1)*255).astype(np.uint8);R2=(wolke(W,H,5,2)*255).astype(np.uint8)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);vg=np.clip(1.18-.95*(((xx/W-.5)/.62)**2+((yy/H-.48)/.66)**2),.0,1)
VG=cv2.merge([(vg*255).astype(np.uint8)]*3)
unten=(np.clip((yy/H-.30)/.7,0,1)*255).astype(np.uint8)
KORN=[cv2.GaussianBlur(rg.normal(0,1,(H//2+60,W//2+60)).astype(np.float32),(0,0),.75) for _ in range(6)]
KORN=[cv2.resize(k/k.std(),None,fx=2,fy=2) for k in KORN]
BR=wolke(W,H,7,9);BR=np.argsort(np.argsort(BR[::4,::4].ravel())).reshape(H//4,W//4).astype(np.float32)/(H*W/16);BR=cv2.resize(BR,(W,H),interpolation=cv2.INTER_CUBIC)
_n=rg.random((H//3,W//3)).astype(np.float32);_n=cv2.resize(cv2.GaussianBlur(_n,(0,0),1.5)-cv2.GaussianBlur(_n,(0,0),9),(W,H),interpolation=cv2.INTER_CUBIC);_n/=_n.std()
DRECK=np.clip((1.55-_n)*2.2,0,1)
GL=rg.uniform(0,1,(130,6))
def glut(im,t,m=1.):
  im=cv2.LUT(im,KURVE)
  o=np.zeros((H//2,W//2,3),np.uint8)
  for a,b,c,d,e,f in GL[:int(130*min(m,1))]:
    sp=70+210*c;y=(b*(H/2+80)-t*sp)%(H/2+80)-20;x=(a*W/2+(26+30*d)*np.sin(t*(.8+1.6*e)+9*f)+t*22)%(W/2)
    r=.5+2.0*d**3;l=(.45+.55*np.sin(t*(7+9*e)+20*f))*(.4+.6*e);l=max(0,l)
    col=(int(30*l),int(120*l+40*l*e),int(255*l));dx,dy=2*np.cos(t+f*9),-sp/F*.9
    cv2.line(o,(int(x*8),int(y*8)),(int((x-dx)*8),int((y-dy)*8)),col,max(1,int(r*1.6)),cv2.LINE_AA,3)
  g=cv2.GaussianBlur(o,(0,0),7);o=cv2.add(o,cv2.convertScaleAbs(g,alpha=2.6));return cv2.multiply(cv2.add(im,cv2.resize(o,(W,H))),VG,scale=1/255)
def rauch(im,t,k=.5,warm=True):
  a=np.roll(R1,(-int(46*t)%H,int(58*t)%W),(0,1));b=np.roll(R2,(-int(80*t)%H,-int(37*t)%W),(0,1))
  m=cv2.multiply(a,b,scale=1/255);m=cv2.subtract(m,34);m=cv2.multiply(m,unten,scale=3.4/255)
  c=(.80,.90,1.0) if warm else(1,.95,.9);s=cv2.merge([cv2.convertScaleAbs(m,alpha=k*q*.30) for q in c]);return cv2.subtract(cv2.add(im,s),0)
def kamera(src,z,cx,cy,t,wack=1.,stoss=0.):
  h,w=src.shape[:2];s=H/h*z*1.03
  jx=wack*(7*np.sin(1.9*t)+4*np.sin(4.3*t+1)+1.6*np.sin(11*t));jy=wack*(6*np.sin(2.3*t+2)+4*np.sin(5.1*t)+1.6*np.sin(13*t))+stoss
  an=np.deg2rad(wack*(.28*np.sin(1.3*t)+.12*np.sin(3.7*t)));c,q=s*np.cos(an),s*np.sin(an)
  hw,hh=(W/2+16)/s,(H/2+16+abs(stoss))/s;X=min(max(cx*w,hw),w-hw);Y=min(max(cy*h,hh),h-hh)
  M=np.float32([[c,-q,W/2+jx-c*X+q*Y],[q,c,H/2+jy-q*X-c*Y]]);return cv2.warpAffine(src,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def schrift(zeilen,w0=920):
  o=np.zeros((H,W,3),np.float32);al=np.zeros((H,W),np.float32)
  for t,y,wg,s,c in zeilen:
    f=ImageFont.truetype(f'schrift/c{wg}.ttf',s)
    while f.getlength(t)>w0:s-=2;f=ImageFont.truetype(f'schrift/c{wg}.ttf',s)
    i=Image.new('L',(W,H));ImageDraw.Draw(i).text((W/2,y),t,font=f,fill=255,anchor='mm');m=np.asarray(i).astype(np.float32)/255
    v=np.clip((yy-(y-s*.5))/s,0,1)[...,None];o=o*(1-m[...,None])+m[...,None]*np.float32(c[::-1])*(1.12-(.42 if wg>1 else .1)*v);al=np.maximum(al,m*(1 if wg!=900 and wg!=800 else .55+.45*DRECK))
  return o,al
def brenn(im,l,p,hell=1.):
  """p 0..1: Schrift brennt sich ein"""
  if p<=0:return im
  o,al=l;q=p*1.35;m=np.clip((q-BR)/.05,0,1);kante=np.clip(1-np.abs(q-.06-BR)/.13,0,1)*(p<1)
  a=al*m;sch=cv2.GaussianBlur(cv2.resize(a,(W//4,H//4)),(0,0),6);sch=np.clip(cv2.resize(sch,(W,H))*1.7,0,.82)[...,None]
  r=im.astype(np.float32)*(1-sch);a=a[...,None];r=r*(1-a)+o*a*hell
  g=al*kante*m;gl=cv2.resize(cv2.GaussianBlur(cv2.resize(g+.10*al*m,(W//4,H//4)),(0,0),7),(W,H))
  r+=np.float32([20,105,255])*(g*1.1+gl*1.5)[...,None];return np.clip(r,0,255).astype(np.uint8)
def finish(im,i,blitz=0.,flack=1.,korn=8):
  im=cv2.convertScaleAbs(im,alpha=flack);r=np.random.default_rng(i)
  if blitz>0:
    d=int(12*blitz);im=im.copy();im[...,2]=np.roll(im[...,2],d,1);im[...,0]=np.roll(im[...,0],-d,1);im=cv2.add(cv2.convertScaleAbs(im,alpha=1+.45*blitz),(8*blitz,26*blitz,52*blitz,0))
  k=KORN[r.integers(6)];a,b=r.integers(0,100,2);n=k[a:a+H,b:b+W]
  im=np.clip(im.astype(np.float32)+n[...,None]*korn,0,255).astype(np.uint8)
  for _ in range(r.integers(0,2)): # Staub und Haare auf dem Film
    x,y=int(r.integers(W)),int(r.integers(H));cv2.ellipse(im,(x,y),(int(r.integers(2,26)),int(r.integers(1,9))),int(r.integers(180)),0,int(r.integers(90,300)),(int(r.choice([8,150])),)*3,1,cv2.LINE_AA)
  if r.random()<.03:x=int(r.integers(W));cv2.line(im,(x,0),(x+3,H),(95,110,120),1,cv2.LINE_AA)
  return im
_x=np.arange(256)/255;_y=np.clip((_x-.035)/.93,0,1);_y=_y*(1-.55)+.55*(_y*_y*(3-2*_y));KURVE=(np.clip(_y*1.04,0,1)*255).astype(np.uint8)
# ---- Ton
SR=48000
def klang(D,trommeln,chor,still,extra=()):
  n=int(D*SR);t=np.arange(n)/SR;r=np.random.default_rng(3);tr=np.zeros(n);ch=np.zeros(n)
  def add(z,at,s):
    a=int(at*SR);e=min(n,a+len(s));z[a:e]+=s[:e-a]
  def filt(x,f0,b):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(X*np.exp(-((np.log(f+1)-np.log(f0))/b)**2),len(x))
  def trom(a,tief=1.):
    u=np.arange(int(1.3*SR))/SR;ph=2*np.pi*(52*tief*u+46*(1-np.exp(-u*26))/26)
    x=np.sin(ph)*np.exp(-u*4.6)+.45*np.sin(1.59*ph)*np.exp(-u*9);x+=.5*filt(r.normal(size=len(u)),420,.8)*np.exp(-u*30)*9;return a*np.tanh(1.9*x)
  for at,a,q in trommeln:add(tr,at,trom(a,q))
  u=np.arange(n)/SR
  for f0,g in((73.4,1),(110,.8),(146.8,.8),(174.6,.5),(220,.35)):
    for v in range(4):
      det=1+r.normal(0,.0035);ph=2*np.pi*f0*det*u+.035*f0/5*np.sin(2*np.pi*(4.6+.3*v)*u+r.random()*6)+r.random()*6
      for k in range(1,28):
        fr=f0*k;am=sum(b*np.exp(-((fr-c)/w)**2) for c,w,b in((430,150,1.),(820,160,.75),(2500,350,.14),(120,90,.45)))/k**.35
        if am>.015:ch+=g*am*np.sin(k*ph)
  ch/=np.abs(ch).max();env=np.interp(t,*zip(*chor));ch*=env
  x=tr+.55*ch
  for at,s in extra:add(x,at,s(r,filt))
  ir=r.normal(size=int(2.6*SR))*np.exp(-np.arange(int(2.6*SR))/SR*2.6);ir=filt(ir,700,1.5);ir/=np.sqrt((ir**2).sum())
  L=n+len(ir);hall=np.fft.irfft(np.fft.rfft(x,L)*np.fft.rfft(ir,L),L)[:n]
  x=x+.42*hall;g=np.ones(n)
  for a,b in still:g*=1-np.clip((t-a)/.04,0,1)*np.clip((b-t)/.01,0,1)*.94
  x=x*g+.012*filt(r.normal(size=n),900,1.2)*4;x*=np.clip((D-t)/.5,0,1);x=np.tanh(x/np.percentile(np.abs(x),99.7)*1.05);return x*.9/np.abs(x).max()
def papier(a=.5,d=.22):
  def f(r,filt):
    u=np.arange(int(d*SR))/SR;x=filt(r.normal(size=len(u)),3800,.55);x/=np.abs(x).max();k=np.repeat(r.random(60)**3,len(u)//60+1)[:len(u)];return a*x*k*np.exp(-u*7)
  return f
def film(name,D,frame,ton):
  c=f'ffmpeg -y -v error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {F} -i - -i {ton} -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -crf 21 -preset veryfast -maxrate 14M -bufsize 20M -c:a aac -b:a 192k -shortest -movflags +faststart {name}.tmp.mp4'
  p=subprocess.Popen(c.split(),stdin=subprocess.PIPE)
  for i in range(int(D*F)):p.stdin.write(frame(i).tobytes())
  p.stdin.close();assert p.wait()==0

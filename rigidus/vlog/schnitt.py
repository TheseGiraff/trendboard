# Vlog-Schnitt. Aufruf im Ordner mit den Clips 1.mp4, 2.mp4, 3.mp4:  python3 <pfad>/vlog/schnitt.py  -> t.mp4
# Je Reel anpassen: S (Schnittliste), UT (Untertitel), mk (Unschaerfe fuer Schilder), ton() (Atmo).
# Braucht: ffmpeg, opencv-python-headless, numpy, scipy, pillow, mido, Schrift Inter (fonts-inter)
import os,sys
HIER=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.dirname(HIER))
import cv2,numpy as np,subprocess,wave
from PIL import Image,ImageDraw,ImageFont
from musik import boom,SR
from scipy.signal import butter,sosfilt
from scipy.signal import fftconvolve
W,H,FPS=1080,1920,24
def lade(f):
  c=cv2.VideoCapture(f);o=[]
  while 1:
    k,i=c.read()
    if not k:return o
    o.append(i)
V={k:lade(k+'.mp4') for k in '123'}
# (Quelle, von, bis, Zoom, Mitte x, Mitte y)
S=[('1',1.7,6.2,1.0,.5,.5),('2',1.0,5.65,1.0,.5,.5),('2',6.0,7.4,1.55,.30,.80),('3',2.95,5.05,1.5,.80,.36),('3',6.95,8.95,1.75,.80,.32)]
T=[];t=0
for s in S:T.append(t);t+=s[2]-s[1]
SCH=t;D=t+1.3
o=lambda i,q:T[i]+q-S[i][1]
SP=o(1,3.75)
UT=[(o(0,4.8),o(0,6.2),'Sie belagern einen Tempel.'),(o(1,1.15),o(1,2.95),'Der Priester lässt sie ein.'),(SP,SP+1.6,'Für einen neuen Spiegel.'),(o(3,3.65),o(3,5.05),'Obwohl der alte noch geht.'),(o(4,7.45),SCH+1.3,'Rigidus tolerat.')]
F=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf',66)
def txt(s):
  l=Image.new('L',(W,160),0);d=ImageDraw.Draw(l);d.text((W//2,80),s,255,font=F,anchor='mm');a=np.array(l)
  l2=Image.new('L',(W,160),0);ImageDraw.Draw(l2).text((W//2,80),s,255,font=F,anchor='mm',stroke_width=7,stroke_fill=255);b=cv2.GaussianBlur(np.array(l2),(0,0),1.5)
  return a.astype(np.float32)[...,None]/255,b.astype(np.float32)[...,None]/255
TX=[(a,b,*txt(s)) for a,b,s in UT]
mk=np.zeros((1344,768),np.uint8);cv2.rectangle(mk,(0,410),(94,462),255,-1);mk=cv2.GaussianBlur(mk,(0,0),5)[...,None]/255.
ma=Image.new('L',(W,200),0);ImageDraw.Draw(ma).text((W//2,100),'RA76',200,font=ImageFont.truetype(os.path.join(HIER,'..','schrift','c700.ttf'),58),anchor='mm');ma=np.array(ma).astype(np.float32)[...,None]/255
def bild(t):
  i=max(k for k in range(len(S)) if T[k]<=t+1e-6);q,a,e,z,cx,cy=S[i];L=V[q]
  f=L[min(len(L)-1,int(round((min(a+t-T[i],e-.02))*FPS)))]
  qt=a+t-T[i]
  if q=='3' or (q=='1' and qt>4.5):f=(f*(1-mk)+cv2.GaussianBlur(f,(0,0),5)*mk).astype(np.uint8)
  if q=='1' and qt<4.3:
    r=cv2.cvtColor(f,cv2.COLOR_BGR2HSV);m=((r[...,0]<8)|(r[...,0]>172))&(r[...,1]>150)&(r[...,2]>120);m=(m*255).astype(np.uint8);m[400:]=0;m[:240]=0;m[:,540:]=0
    if m.any():
      m=cv2.GaussianBlur(cv2.dilate(m,np.ones((15,25))),(0,0),4)[...,None]/255.;f=(f*(1-m)+cv2.GaussianBlur(f,(0,0),9)*m).astype(np.uint8)
  h,w=f.shape[:2];bw=w/z;bh=bw*H/W
  if bh>h/z:bh=h/z;bw=bh*W/H
  x=np.clip(cx*w-bw/2,0,w-bw);y=np.clip(cy*h-bh/2,0,h-bh)
  g=cv2.warpAffine(f,np.float32([[W/bw,0,-x*W/bw],[0,H/bh,-y*H/bh]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
  g=cv2.addWeighted(g,1.35,cv2.GaussianBlur(g,(0,0),2.2),-.35,0).astype(np.float32)
  if t>=SCH:g*=1-.62*min(1,(t-SCH)/.25)
  for a,b,v,k in TX:
    if a<=t<b:
      Y=1440;r=g[Y:Y+160];r=r*(1-k*.82);g[Y:Y+160]=r*(1-v)+255*v
  if t>=SCH+.25:
    r=g[1600:1800];g[1600:1800]=r*(1-ma)+np.array([120,190,235])*ma
  return np.clip(g,0,255).astype(np.uint8)
def ton():
  def l(f):
    x=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout;return np.frombuffer(x,np.float32).reshape(-1,2).copy()
  v={k:l(k+'.mp4') for k in '123'};n=int(D*SR);y=np.zeros((n,2))
  def add(q,von,bis,at,g=1,f=.03):
    s=q[int(max(0,von)*SR):int(bis*SR)].copy();k=int(f*SR);s[:k]*=np.linspace(0,1,k)[:,None];s[-k:]*=np.linspace(1,0,k)[:,None];i=int(at*SR);s=s[:n-i];y[i:i+len(s)]+=s*g
  for k,(q,von,bis,*_) in enumerate(S):add(v[q],von-.03,bis+.03,max(0,T[k]-.03),1.15)
  add(v['3'],.45,1.95,SP-.05,1.2,.05)
  m=sosfilt(butter(2,[140,3800],'band',fs=SR,output='sos'),v['2'],axis=0)
  y[:int(2.9*SR)]*=.55
  add(m,3.4,6.0,T[1]+2.3,.8,.35)
  for k in range(4):add(m,[3.9,4.6,4.2,4.8][k],[6.9,7.6,7.2,7.8][k],T[2]+.3+k*1.7,[1.5,1.15,1.0,.8][k],.6)
  for h,g in((.08,.75),(.36,.8),(.64,1.)):
    w=boom(g,1.2);i=int((SCH+h)*SR);w=w[:n-i];y[i:i+len(w)]+=w[:,None]*.30
  y*=np.clip((D-np.arange(n)/SR)/.3,0,1)[:,None];y=np.tanh(y*1.1);y/=np.abs(y).max()*1.03
  z=wave.open('r.wav','wb');z.setnchannels(2);z.setsampwidth(2);z.setframerate(SR);z.writeframes((y*32767).astype('<i2').tobytes());z.close()
if __name__=='__main__':
  ton();p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -i r.wav -af loudnorm=I=-14:TP=-1.2:LRA=14 -ar 48000 -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest t.mp4'.split(),stdin=subprocess.PIPE)
  for k in range(int(D*FPS)):p.stdin.write(bild(k/FPS).tobytes())
  p.stdin.close();print(p.wait(),round(D,2),[round(x,2) for x in T],round(SCH,2))

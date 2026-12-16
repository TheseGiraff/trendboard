import sys;from look import *
S=lade('material/bild.jpg');D=10.6;T1,T3=2.8,7.0
A=schrift([('Man sagte ihm:',1220,1,92,WH)]);A2=schrift([('„Du kannst auch',1335,900,88,G),('zweimal gehen.“',1440,900,88,G)])
B=schrift([('Er ging einmal.',962,900,132,(255,246,226))]);Z=schrift([('RIGIDUS TOLERAT.',1250,900,122,G),('Rigidus erträgt es.',1375,1,84,WH),('RA76',1490,700,42,GR)])
unt=cv2.merge([(np.clip(1-(yy/H-.52)/.16*.6,.4,1)*255).astype(np.uint8)]*3)
c={}
def vid(v):
  x=min(max(v*60,0),388);k=int(round(x))+1
  if k not in c:
    c.clear();a=lade(f'material/einzelbilder/{k:04d}.jpg');a=cv2.resize(a,(1152,2016),interpolation=cv2.INTER_LANCZOS4);c[k]=cv2.addWeighted(a,1.25,cv2.GaussianBlur(a,(0,0),2.4),-.25,0)
  return c[k]
ST=(3.6,5.4);band=np.exp(-((yy-960)/105)**4)[...,None]
def frame(i):
  t=i/F;fl=1.06+.05*np.sin(17*t)*np.sin(5.3*t)+.04*np.sin(31*t);bl=0
  if t<T1:
    im=kamera(S,2.3+.17*t,.50,.305,t,.9+.5*t/2.8);im=cv2.multiply(im,unt,scale=1/255);im=rauch(im,t,.5);im=glut(im,t,.5+.3*t);im=brenn(im,A,t/.4+.5);im=brenn(im,A2,(t-1.2)/.4)
  elif t<T3:
    q=18*np.exp(-(t-T1)*8)*np.sin((t-T1)*38)+sum(9*np.exp(-(t-a)*9)*np.sin((t-a)*40) for a in ST if t>=a);bl=max(0,1-(t-T1)/.18)
    im=kamera(vid(.3+t-T1),1.0+.07*np.exp(-(t-T1)*9),.5,.5,t,.35,q);im=rauch(im,t,.5);im=glut(im,t,.6)
    if 3.74<t<5.32:
      im=(im*(1-.74*min(1,(t-3.74)/.12)*band)).astype(np.uint8);im=brenn(im,B,(t-3.76)/.25,1+.5*max(0,1-(t-3.76)/.5))
  else:
    bl=max(0,1-(t-T3)/.2);im=kamera(vid(4.5+.6*(t-T3)),1.04+.02*(t-T3),.5,.45,t,.35,14*np.exp(-(t-T3)*8)*np.sin((t-T3)*38))
    im=cv2.convertScaleAbs(im,alpha=.72);im=cv2.multiply(im,unt,scale=1/255);im=rauch(im,t,.5);im=glut(im,t);im=brenn(im,Z,(t-T3-.1)/.5);fl*=min(1,(D-t)/.35)
  return finish(im,i,bl,fl,2.2)
if sys.argv[1:]:cv2.imwrite('vorschau.png',np.hstack([cv2.resize(frame(int(x*F)),(432,768)) for x in(01.4,2.5,3.2,3.9,5.6,8)]))
else:film('reel',D,frame,'material/ton.wav')

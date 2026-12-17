# Echte Horizontal-Sonnenuhr: Stundenlinien tan(w)=sin(Breite)*tan(15 Grad*h), Fusspunkt S, XII unter der Flossenspitze
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
I=cv2.imread('uhr.jpg');H,W=I.shape[:2];C=np.array([749.,1357.]);S0=np.array([792.,1443.]);N0=np.array([675.,1207.]);B=np.radians(52.4)
L=np.linalg.cholesky(np.array([[238.**2,4284],[4284,216.**2]]));d=np.linalg.solve(L,N0-S0);d/=np.linalg.norm(d)
A=L@np.array([[-d[1],-d[0]],[d[0],-d[1]]])          # Einheitskreis (x rechts=3 Uhr, y nach unten) -> Bild
sy=float(np.linalg.solve(A,S0-C)[1])
def win(h):
  t=15*(h-12);return np.degrees(np.arctan2(np.sin(B)*np.sin(np.radians(t)),np.cos(np.radians(t))))
def strahl(h,r):
  w=np.radians(win(h));u=np.array([np.sin(w),-np.cos(w)]);b=sy*u[1];k=-b+np.sqrt(b*b-sy*sy+r*r);return np.array([0,sy])+k*u
Z=700;R=1.0
def einheit2px(p):return (np.array(p)/R+1)*Z
M=A@np.eye(2)*R/Z;M=np.hstack([M,(C-A@np.array([R,R]))[:,None]])
F=ImageFont.truetype(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','schrift','c700.ttf'),118)
m=Image.new('L',(2*Z,2*Z),0);D=ImageDraw.Draw(m)
NAM=dict(zip(range(6,19),'VI VII VIII IX X XI XII I II III IV V VI'.split()))
for h,n in NAM.items():
  p=strahl(h,.877);w=np.degrees(np.arctan2(p[0],-p[1]));t=Image.new('L',(420,200),0);ImageDraw.Draw(t).text((210,100),n,255,font=F,anchor='mm',stroke_width=2,stroke_fill=255)
  t=t.resize((int(420*.86),200)).rotate(-w,expand=True,resample=3);q=einheit2px(p);m.paste(255,(int(q[0]-t.width/2),int(q[1]-t.height/2)),t)
  a,b=einheit2px(np.array([0,sy])+(strahl(h,.70)-np.array([0,sy]))*.42),einheit2px(strahl(h,.715));D.line([tuple(a),tuple(b)],fill=170,width=6)
m=cv2.warpAffine(cv2.GaussianBlur(np.array(m),(0,0),1.5),M,(W,H),flags=cv2.INTER_AREA).astype(np.float32)/255
fin=np.zeros((H,W),np.uint8);cv2.fillPoly(fin,[np.array([[683,1031],[701,1031],[727,1132],[741,1180],[761,1270],[791,1365],[806,1440],[790,1447],[774,1415],[667,1205],[668,1200],[690,1193],[700,1175],[700,1150],[690,1110],[683,1050]],np.int32)],255,cv2.LINE_AA)
fin=cv2.GaussianBlur(fin,(0,0),1.1).astype(np.float32)/255;m*=1-fin
kr=np.zeros((H,W),np.uint8);t=np.linspace(0,2*np.pi,400);cv2.fillPoly(kr,[(C+(A@np.array([np.cos(t),np.sin(t)])).T*1.0).astype(np.int32)],255,cv2.LINE_AA)
kr=cv2.GaussianBlur(kr,(0,0),2).astype(np.float32)/255
# Krone wegretuschieren
k=np.zeros((H,W),np.uint8);cv2.fillPoly(k,[np.array([[978,1262],[1012,1262],[1018,1338],[1001,1338],[995,1300]],np.int32)],255);k=cv2.GaussianBlur(k,(0,0),2.5)[...,None]/255.
I=(I*(1-k)+cv2.warpAffine(I,np.float32([[1,0,-38],[0,1,-6]]),(W,H))*k).astype(np.uint8)
G=I.astype(np.float32);sh=lambda a,x,y:cv2.warpAffine(a,np.float32([[1,0,x],[0,1,y]]),(W,H))
li=np.clip(sh(m,-1.6,-1.8)-m,0,1);da=np.clip(sh(m,1.2,1.4)*m,0,1)
G=G*(1-m[...,None]*.80)+li[...,None]*np.array([70,105,125]);G=np.clip(G*(1-da[...,None]*.12),0,255)
Y,X=np.mgrid[:H,:W].astype(np.float32)
def uhr(h):
  T=C+A@strahl(h,.735);s=np.zeros((H,W),np.uint8);cv2.fillPoly(s,[np.round(np.array([S0,N0,T])*16).astype(np.int32)],255,cv2.LINE_AA,4)
  a=cv2.GaussianBlur(s,(0,0),1.8).astype(np.float32);b=cv2.GaussianBlur(s,(0,0),5).astype(np.float32);w=np.clip(np.hypot(X-735,Y-1325)/210,0,1);s=(a*(1-w)+b*w)/255*kr*(1-fin)
  o=G*(1+.30*kr*(1-s)*(1-fin*.4))[...,None]*np.array([.90,1,1.06])**kr[...,None];o*=1-s[...,None]*np.array([.70,.74,.78])
  return np.clip(o,0,255).astype(np.uint8)
if __name__=='__main__':
  c=lambda i:cv2.resize(i[1000:1640,440:1080],(1000,1000),interpolation=3);cv2.imwrite('/tmp/t.jpg',np.hstack([c(uhr(8)),c(uhr(7))]),[1,92]);print({NAM[h]+str(h):round(win(h),1) for h in NAM})

# python3 up.py datei mime uploadId ext credId date exp sig  < token
import base64,json,subprocess,sys
f,m,u,ext,cid,D,X,S=sys.argv[1:];T=sys.stdin.read().strip()
K=f"images/{u}.{ext}";C=f"{cid}/{D[:8]}/us-east-1/s3/aws4_request";B="leonardoai-temporary-uploads-prod";A="AWS4-HMAC-SHA256"
P=json.dumps({"expiration":X,"conditions":[["content-length-range",0,26214400],["eq","$Content-Type",m],{"Content-Type":m},{"x-amz-meta-upload_type":"INIT"},{"bucket":B},{"X-Amz-Algorithm":A},{"X-Amz-Credential":C},{"X-Amz-Date":D},{"X-Amz-Security-Token":T},{"key":K}]},separators=(',',':'))
F={"Content-Type":m,"x-amz-meta-upload_type":"INIT","bucket":B,"X-Amz-Algorithm":A,"X-Amz-Credential":C,"X-Amz-Date":D,"X-Amz-Security-Token":T,"key":K,"Policy":base64.b64encode(P.encode()).decode(),"X-Amz-Signature":S}
c=["curl","-sS","-m","90","-w","\nHTTP %{http_code}"]
for k,v in F.items():c+=["--form-string",f"{k}={v}"]
r=subprocess.run(c+["-F",f"file=@{f};type={m}",f"https://{B}.s3-accelerate.amazonaws.com/"],capture_output=True,text=True);print(r.stdout[-600:],r.stderr[-300:])

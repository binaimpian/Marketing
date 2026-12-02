import subprocess,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
D='/tmp/claude-0/-home-user-marketing/477db7ae-ea79-5d5a-8d2b-e75f0b40c9bd/scratchpad/bk8/'
SRC=D+'v.mp4'; OUT=sys.argv[1]; ONLY=sys.argv[2] if len(sys.argv)>2 else None  # ONLY="t0,t1" preview
W,H,FPS=1920,1080,30
SEG=[ # (t0,t1, xmin,xmax, old,new)
 (203.4,205.4, 888,1029, "10'x7'",      "10'x9'"),
 (208.9,212.5, 844,1075, "10'x7' Ok",   "10'x9' Ok"),
 (244.8,247.0, 812,1105, "10'x7' Juga", "10'x9' Juga"),
 (343.9,345.1, 779,1142, "Kontak Kami", "Contact Kami"),
]
FONT=ImageFont.truetype(D+'fonts/p800.ttf',54)
Y0,Y1=870,1000
def ymask(a):
    a=a.astype(np.int16); return (a[...,0]>200)&(a[...,1]>150)&(a[...,1]<215)&(a[...,2]<80)
def layer(text,cx,top):
    # render text layer RGBA full width strip Y0:Y1
    im=Image.new('RGBA',(W,Y1-Y0),(0,0,0,0)); d=ImageDraw.Draw(im)
    tmp=Image.new('L',(W,Y1-Y0)); ImageDraw.Draw(tmp).text((cx,60),text,font=FONT,fill=255,anchor='ms')
    ys,xs=np.nonzero(np.array(tmp)); dx=cx-(xs.min()+xs.max())/2; dy=(top-Y0)-ys.min()
    x,y=cx+dx,60+dy
    sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).text((x+4,y+4),text,font=FONT,fill=(0,0,0,150),anchor='ms',stroke_width=3,stroke_fill=(0,0,0,150))
    sh=sh.filter(ImageFilter.GaussianBlur(1.5)); im=Image.alpha_composite(im,sh); d=ImageDraw.Draw(im)
    d.text((x,y),text,font=FONT,fill=(252,192,22,255),anchor='ms',stroke_width=3,stroke_fill=(18,18,18,255))
    return np.array(im).astype(np.float32)/255
prep={}
def frames_of(seg):
    return range(int(round(seg[0]*FPS)),int(round(seg[1]*FPS))+1)
fi2seg={}
for k,s in enumerate(SEG):
    for f in frames_of(s): fi2seg[f]=k
# pass 1: per segment, find reference full-opacity frames
def strip(a,s): 
    m=ymask(a[Y0:Y1]); m[:, :s[2]-25]=False; m[:, s[3]+25:]=False; return m
start,end=0,None
if ONLY: a,b=map(float,ONLY.split(',')); start=int(a*FPS); end=int(b*FPS)
cmd=['ffmpeg','-v','error','-ss',f'{start/FPS:.4f}','-i',SRC]+(['-t',f'{(end-start)/FPS:.4f}'] if end else [])+['-f','rawvideo','-pix_fmt','rgb24','-']
dec=subprocess.Popen(cmd,stdout=subprocess.PIPE,bufsize=10**8)
enc_cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-']
if not ONLY: enc_cmd+=['-i',SRC,'-map','0:v','-map','1:a','-c:a','copy']
enc_cmd+=['-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',OUT]
enc=subprocess.Popen(enc_cmd,stdin=subprocess.PIPE)
buf={}  # segment frame buffer to compute reference mask first
log=[]
def process(k,frames):
    s=SEG[k]
    ms=[strip(a,s) for _,a in frames]; ns=np.array([m.sum() for m in ms])
    def bb(m):
        x=np.nonzero(m)[1]; return (x.min(),x.max()) if len(x) else (-99,-99)
    bbs=[bb(m) for m in ms]
    good=[i for i in range(len(ms)) if abs(bbs[i][0]-s[2])<=4 and abs(bbs[i][1]-s[3])<=4]
    full=np.median(ns[good])
    ref=np.zeros_like(ms[0]); 
    for i in good: ref|=ms[i]
    ys,xs=np.nonzero(ref); top=ys.min()+Y0; cx=(xs.min()+xs.max())/2
    # removal mask: fill + outline + shadow
    rm=cv2.dilate(ref.astype(np.uint8),np.ones((11,11),np.uint8))
    rm|=np.roll(np.roll(rm,5,0),5,1); rm=cv2.dilate(rm,np.ones((3,3),np.uint8))
    L=layer(s[5],cx,top); al=L[...,3:4]
    out=[]
    for i,(fi,a) in enumerate(frames):
        if ns[i]<30 or abs(bbs[i][0]-s[2])>14 or bbs[i][1]>s[3]+14: out.append((fi,a)); continue
        op=min(1.0,ns[i]/full)
        st=a[Y0:Y1].copy()
        bgr=cv2.cvtColor(st,cv2.COLOR_RGB2BGR); inp=cv2.inpaint(bgr,rm,6,cv2.INPAINT_TELEA); inp=cv2.cvtColor(inp,cv2.COLOR_BGR2RGB).astype(np.float32)/255
        comp=inp*(1-al*op)+L[...,:3]*al*op
        b=a.copy(); b[Y0:Y1]=(comp*255+.5).astype(np.uint8); out.append((fi,b))
        log.append((round(fi/FPS,3),s[5],round(op,2)))
    return out
fi=start; pend=None
while True:
    raw=dec.stdout.read(W*H*3)
    if len(raw)<W*H*3: break
    a=np.frombuffer(raw,np.uint8).reshape(H,W,3)
    k=fi2seg.get(fi)
    if k is not None:
        if pend is None or pend[0]!=k:
            if pend: [enc.stdin.write(x.tobytes()) for _,x in process(*pend)]
            pend=(k,[])
        pend[1].append((fi,a))
    else:
        if pend: [enc.stdin.write(x.tobytes()) for _,x in process(*pend)]; pend=None
        enc.stdin.write(raw)
    fi+=1
if pend: [enc.stdin.write(x.tobytes()) for _,x in process(*pend)]
enc.stdin.close(); enc.wait()
from collections import Counter
print(Counter(t for _,t,_ in log)); print([l for l in log if l[2]<1])

import subprocess,numpy as np,sys
src=sys.argv[1]; t0=float(sys.argv[2]); t1=float(sys.argv[3])
W,H=1920,1080; Y0,Y1=860,1010
p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(t0),'-i',src,'-t',str(t1-t0),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
i=0
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3:break
    a=np.frombuffer(b,np.uint8).reshape(H,W,3)[Y0:Y1].astype(int)
    r,g,bb=a[...,0],a[...,1],a[...,2]
    m=(r>200)&(g>150)&(g<215)&(bb<80)
    ys,xs=np.nonzero(m)
    if len(xs)>50: print(f"{t0+i/30:7.3f} n={len(xs):5d} x={xs.min()}-{xs.max()} y={ys.min()+Y0}-{ys.max()+Y0} col={a[m].mean(0).astype(int)}")
    else: print(f"{t0+i/30:7.3f} none")
    i+=1

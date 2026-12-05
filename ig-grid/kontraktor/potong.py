# Potong grid-penuh.png kepada 9 posting 1080x1350 + pratonton profil. Guna: python3 potong.py
from PIL import Image, ImageDraw
import os
d=os.path.dirname(os.path.abspath(__file__));im=Image.open(f'{d}/grid-penuh.png').convert('RGB')
os.makedirs(f'{d}/posting',exist_ok=True);cw,ch,rows=1012.5,1350,3;N=rows*3
for k in range(N):
    r,c=divmod(k,3);x=round(c*cw);n=N-k
    im.crop((x,r*ch,x+1080,(r+1)*ch)).save(f'{d}/posting/post-{n:02d}_baris{r+1}-lajur{c+1}.jpg',quality=93)
# pratonton profil IG (grid 3:4, jurang 4px)
s=0.36;tw,th=round(cw*s),round(ch*s);g=4;W=tw*3+g*2;H=th*3+g*2
pv=Image.new('RGB',(W,H+90),'black');dr=ImageDraw.Draw(pv);dr.text((W//2-60,35),'binarumahimpian',fill='white')
for k in range(N):
    r,c=divmod(k,3);x=round(c*cw)+34
    t=im.crop((x,r*ch,x+round(cw),(r+1)*ch)).resize((tw,th));pv.paste(t,(c*(tw+g),90+r*(th+g)))
pv.save(f'{d}/pratonton-profil.jpg',quality=92)

# Sg. Manggis 3, versi TikTok (1080x1920): data sama seperti sg_manggis_3.py, susun atur skrin tegak
import os
exec(open(os.path.join(os.path.dirname(__file__), "sg_manggis_3.py")).read())
FORMAT = "tiktok"
OUT = "video-pelan-sg-manggis-3-tiktok.mp4"
FIT = (90, 452, 900, 838)        # pelan berpusat di x=540; kad di bawahnya
FIT_H_UNITS = 35
DIM_GAP = 60
LABEL_SCALE = 1.0

from PIL import Image
import glob, os
d = os.path.dirname(os.path.abspath(__file__))
fs = sorted(glob.glob(os.path.join(d, 'halaman-*.png')))
W, H, g, c = 420, 594, 20, 4
r = (len(fs) + c - 1) // c
s = Image.new('RGB', (c * W + (c + 1) * g, r * H + (r + 1) * g), '#d9d9d9')
for i, f in enumerate(fs):
    s.paste(Image.open(f).convert('RGB').resize((W, H)), (g + (i % c) * (W + g), g + (i // c) * (H + g)))
s.save(os.path.join(d, '00-semua-halaman.jpg'), quality=85)
print(len(fs), 'halaman')

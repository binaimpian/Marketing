from PIL import Image
import glob, os
d = os.path.dirname(os.path.abspath(__file__))
fs = sorted(glob.glob(os.path.join(d, 'rough-*.png')))
W, H, g = 360, 640, 20
s = Image.new('RGB', (len(fs) * W + (len(fs) + 1) * g, H + 2 * g), '#e9e9e9')
for i, f in enumerate(fs):
    s.paste(Image.open(f).convert('RGB').resize((W, H)), (g + i * (W + g), g))
s.save(os.path.join(d, '00-semua-rough.jpg'), quality=85)

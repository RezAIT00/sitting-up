"""Two columns of pictures on one sheet, with their names: python tools/look/sheet2.py out.jpg a.png b.png ..."""
import sys, os
from PIL import Image, ImageDraw
out, *names = sys.argv[1:]; names = [n for n in names if os.path.exists(n)]; W, H = 960, 540
im = Image.new('RGB', (W * 2, H * max(1, (len(names) + 1) // 2))); d = ImageDraw.Draw(im)
for i, n in enumerate(names):
    x, y = i % 2 * W, i // 2 * H; im.paste(Image.open(n).convert('RGB').resize((W, H), Image.LANCZOS), (x, y)); d.text((x + 8, y + H - 16), '/'.join(n.replace('\\', '/').split('/')[-2:]), fill=(255, 210, 120))
im.save(out, quality=93); print(out, len(names), 'pictures')

#!/usr/bin/env python3
"""يولّد كل أيقونات فواتيري من assets/app-icon-source.png:
أندرويد (العادية والدائرية والمتكيّفة بطبقتين، وشاشة البداية)، وندوز (ico + png)، والشعار داخل التطبيق (webp).
الأيقونة المتكيّفة: التصميم كاملاً داخل المنطقة الآمنة (حتى لا تقصّ سامسونج كلمة «فواتيري») فوق خلفية بتدرّج الأيقونة نفسها."""
import os, io, base64
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'assets', 'app-icon-source.png')
RES = os.path.join(ROOT, 'mobile', 'android', 'app', 'src', 'main', 'res')
C1, C2 = (36, 66, 140), (22, 150, 136)  # أزرق أعلى اليسار ← أخضر مائي أسفل اليمين (من الأيقونة)

src = Image.open(SRC).convert('RGBA')
src = src.crop(src.split()[3].getbbox())
side = max(src.size)
sq = Image.new('RGBA', (side, side), (0, 0, 0, 0)); sq.paste(src, ((side - src.width) // 2, (side - src.height) // 2)); src = sq


def grad(w, h):
    """تدرّج قُطري بلون الأيقونة."""
    g = Image.new('RGB', (64, 64))
    px = g.load()
    for y in range(64):
        for x in range(64):
            t = (x + y) / 126
            px[x, y] = tuple(round(C1[i] + (C2[i] - C1[i]) * t) for i in range(3))
    return g.resize((w, h), Image.BICUBIC).convert('RGBA')


def fit(img, size):
    return img.resize((size, size), Image.LANCZOS)


def save(img, path, **kw):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path, **kw)


# ---------- أندرويد ----------
LEG = {'mdpi': 48, 'hdpi': 72, 'xhdpi': 96, 'xxhdpi': 144, 'xxxhdpi': 192}
for d, px in LEG.items():
    icon = fit(src, px)
    save(icon, f'{RES}/mipmap-{d}/ic_launcher.png')
    # الدائرية: دائرة بالتدرّج والتصميم داخلها بحجم يبقي الكلمة ظاهرة
    rnd = grad(px, px); m = Image.new('L', (px * 4, px * 4), 0); ImageDraw.Draw(m).ellipse((0, 0, px * 4 - 1, px * 4 - 1), fill=255)
    rnd.putalpha(m.resize((px, px), Image.LANCZOS))
    inner = fit(src, round(px * 0.80)); o = (px - inner.width) // 2
    lay = Image.new('RGBA', (px, px), (0, 0, 0, 0)); lay.paste(inner, (o, o), inner)
    rnd = Image.alpha_composite(rnd, lay); rnd.putalpha(m.resize((px, px), Image.LANCZOS))
    save(rnd, f'{RES}/mipmap-{d}/ic_launcher_round.png')
    # المتكيّفة: 108dp، والظاهر 72dp في المنتصف
    full = round(px * 108 / 48)
    fg = Image.new('RGBA', (full, full), (0, 0, 0, 0)); inner = fit(src, round(full * 0.70)); o = (full - inner.width) // 2
    fg.paste(inner, (o, o), inner)
    save(fg, f'{RES}/mipmap-{d}/ic_launcher_foreground.png')
    save(grad(full, full), f'{RES}/mipmap-{d}/ic_launcher_background.png')

for name in ('ic_launcher.xml', 'ic_launcher_round.xml'):
    p = f'{RES}/mipmap-anydpi-v26/{name}'
    open(p, 'w').write('<?xml version="1.0" encoding="utf-8"?>\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
                       '    <background android:drawable="@mipmap/ic_launcher_background"/>\n    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>\n</adaptive-icon>\n')
open(f'{RES}/values/ic_launcher_background.xml', 'w').write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">#1F5A8C</color>\n</resources>\n')

# شاشة البداية: تدرّج كامل والأيقونة في المنتصف
import glob
for p in glob.glob(f'{RES}/drawable*/splash.png'):
    w, h = Image.open(p).size
    bg = grad(w, h); s = round(min(w, h) * 0.42); ic = fit(src, s)
    sh = Image.new('RGBA', (w, h), (0, 0, 0, 0)); a = ic.split()[3].point(lambda v: v * 0.35)
    shadow = Image.new('RGBA', ic.size, (0, 0, 0, 255)); shadow.putalpha(a)
    sh.paste(shadow, ((w - s) // 2, (h - s) // 2 + max(2, s // 30)), shadow); sh = sh.filter(ImageFilter.GaussianBlur(max(2, s // 40)))
    bg = Image.alpha_composite(bg, sh); bg.paste(ic, ((w - s) // 2, (h - s) // 2), ic)
    bg.convert('RGB').save(p)

# ---------- وندوز ----------
D = os.path.join(ROOT, 'desktop', 'build')
fit(src, 512).save(os.path.join(D, 'icon.png'))
fit(src, 256).save(os.path.join(D, 'icon.ico'), sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])

# ---------- داخل التطبيق ----------
buf = io.BytesIO(); fit(src, 256).save(buf, 'WEBP', quality=90, method=6)
open(os.path.join(ROOT, 'web', 'vendor', 'appicon.webp.b64'), 'w').write(base64.b64encode(buf.getvalue()).decode())
buf = io.BytesIO(); fit(src, 64).save(buf, 'PNG', optimize=True)
open(os.path.join(ROOT, 'web', 'vendor', 'favicon.png.b64'), 'w').write(base64.b64encode(buf.getvalue()).decode())
print('icons ok')

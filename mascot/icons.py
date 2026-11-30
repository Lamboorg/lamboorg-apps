# all icons from the new mascot (logo-103.png: 103x103 pixel art on white, the cat bleeds off the bottom)
from PIL import Image, ImageDraw, ImageFilter
import numpy as np, os
sp = Image.open('logo-103.png').convert('RGBA'); Z = sp.size[0]
A = '/home/claude/lamboorg-apps'; R = A + '/android/app/src/main/res'; SITE = '/home/claude/lamboorg/out'
def art(S, frac=1.0):
    """white square S, the logo frac of its width, centred, sitting on the bottom edge (crisp pixels: nearest, then smooth down)"""
    big = sp.resize((Z * 12, Z * 12), Image.NEAREST)
    w = int(S * frac); im = Image.new('RGBA', (S, S), (255, 255, 255, 255))
    im.paste(big.resize((w, w), Image.LANCZOS), ((S - w) // 2, S - w)); return im
def masked(im, shape, r=.22):
    S = im.size[0]; m = Image.new('L', (S * 4, S * 4), 0); d = ImageDraw.Draw(m)
    if shape == 'circle': d.ellipse((0, 0, S * 4 - 1, S * 4 - 1), fill=255)
    else: d.rounded_rectangle((0, 0, S * 4 - 1, S * 4 - 1), radius=int(S * 4 * r), fill=255)
    im = im.copy(); im.putalpha(m.resize((S, S), Image.LANCZOS)); return im
# site
art(180).convert('RGB').save(SITE + '/icon-180.png'); masked(art(192), 'r').save(SITE + '/icon-192.png'); masked(art(512), 'r').save(SITE + '/icon-512.png')
art(512, .8).convert('RGB').save(SITE + '/icon-maskable.png')
for f in ('icon-180.png', 'icon-192.png', 'icon-512.png', 'icon-maskable.png'): Image.open(SITE + '/' + f).save(SITE + '/site/' + f)
# android launcher
for d, f in {'mdpi': 1, 'hdpi': 1.5, 'xhdpi': 2, 'xxhdpi': 3, 'xxxhdpi': 4}.items():
    p = R + '/mipmap-' + d
    masked(art(int(48 * f)), 'r', .18).save(p + '/ic_launcher.png'); masked(art(int(48 * f), .92), 'circle').save(p + '/ic_launcher_round.png')
    S = int(108 * f); fg = Image.new('RGBA', (S, S), (255, 255, 255, 255)); _a = art(S, .66).crop((int(S * .17), int(S * .34), int(S * .17) + int(S * .66), S)); fg.paste(_a, (int(S * .17), int(S * .26)))   # adaptive: the launcher shows the middle 2/3, so the cat is smaller and still bleeds off the bottom
    fg.save(p + '/ic_launcher_foreground.png'); Image.new('RGBA', (S, S), (255, 255, 255, 255)).save(p + '/ic_launcher_background.png')
    a = np.asarray(fg.convert('L')); m = Image.fromarray(((a < 70) * 255).astype(np.uint8))   # themed icon: the black outlines
    w = Image.new('RGBA', (S, S), (255, 255, 255, 0)); w.putalpha(m); w.save(p + '/ic_launcher_monochrome.png')
# notification icon: the head's silhouette in white
bg = np.load('bgmask.npy')[:, 14:117]
head = np.zeros((103, 103), bool); head[6:6 + 97] = ~bg
L = np.asarray(sp.convert('L'))
eye = (L < 45); eye[:, :18] = False; eye[:, 70:] = False; eye[:48] = False; eye[76:] = False   # the big black eye becomes a hole
band = np.zeros_like(head); band[38:50] = True   # a gap under the bandana so it reads as a headband
sil_a = head & ~eye
sil = Image.fromarray((sil_a * 255).astype(np.uint8)).crop((4, 4, 103, 82))
side = max(sil.size); sq = Image.new('L', (side, side), 0); sq.paste(sil, ((side - sil.width) // 2, side - sil.height))
for d, s in {'mdpi': 24, 'hdpi': 36, 'xhdpi': 48, 'xxhdpi': 72, 'xxxhdpi': 96}.items():
    a = sq.resize((side * 8, side * 8), Image.NEAREST).resize((s, s), Image.LANCZOS)
    w = Image.new('RGBA', (s, s), (255, 255, 255, 0)); w.putalpha(a); w.save(R + '/drawable-' + d + '/ic_notif.png')
# Android 12 splash: the cat on a white circle
spl = Image.new('RGBA', (1152, 1152), (0, 0, 0, 0)); spl.alpha_composite(masked(art(768, .9), 'circle'), (192, 192)); spl.save(R + '/drawable/splash_icon.png')
# desktop: rounded tile with transparent corners and a soft shadow
S = 1024; m = 56; inner = S - 2 * m
tile = masked(art(inner), 'r', .23); out = Image.new('RGBA', (S, S), (0, 0, 0, 0))
sh = Image.new('RGBA', (S, S), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((m, m + 10, S - m, S - m + 10), radius=int(inner * .23), fill=(0, 0, 0, 70))
out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); out.alpha_composite(tile, (m, m)); out.save(A + '/desktop/build/icon.png')
# preview sheet
sheet = Image.new('RGBA', (1100, 560), (40, 44, 52, 255))
sheet.alpha_composite(Image.open(SITE + '/icon-512.png'), (20, 24))
sheet.alpha_composite(Image.open(R + '/mipmap-xxxhdpi/ic_launcher_round.png').resize((192, 192)), (560, 30))
fgx = Image.open(R + '/mipmap-xxxhdpi/ic_launcher_foreground.png'); s = fgx.size[0]
sheet.alpha_composite(masked(fgx.crop((int(s * .167),) * 2 + (int(s * .833),) * 2).resize((192, 192)), 'circle'), (780, 30))
sheet.alpha_composite(Image.open(SITE + '/icon-192.png').resize((96, 96)), (560, 260)); sheet.alpha_composite(Image.open(SITE + '/icon-192.png').resize((48, 48)), (680, 284))
n = Image.open(R + '/drawable-xxxhdpi/ic_notif.png'); sheet.alpha_composite(n, (760, 260))
sheet.alpha_composite(Image.open(R + '/mipmap-xxxhdpi/ic_launcher_monochrome.png').resize((160, 160)), (880, 260))
sheet.save('sheet.png'); print('ok')

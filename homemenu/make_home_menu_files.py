#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Optional: English HOME menu title and icon for DQ Heroes I-II (Switch).

The HOME menu reads the title and icon from the game's Control NCA, which a LayeredFS mod cannot replace.
This tool builds the English replacement files from YOUR OWN control.nacp and icon_Japanese.dat (extracted
from your dump); no game data is shipped. It needs Python 3.8+, Pillow and numpy.

  python make_home_menu_files.py CONTROL.NACP ICON_JAPANESE.DAT [OUTPUT_FOLDER]

Writes control.nacp (English name and publisher in the American and British English slots; the Japanese
entry is kept), icon_AmericanEnglish.dat and icon_BritishEnglish.dat (256x256 JPEG: the Japanese subtitle
line removed, "for Nintendo Switch" centred under the logo).
"""
import sys, os
import numpy as np
from PIL import Image, ImageFilter

NAME = 'Dragon Quest Heroes Ⅰ・Ⅱ for Nintendo Switch'
PUBLISHER = 'Square Enix'
SLOT = 0x300   # per language: 0x200 name + 0x100 publisher (UTF-8, NUL padded)

def build_nacp(src):
    d = bytearray(open(src, 'rb').read())
    if len(d) != 0x4000: sys.exit('control.nacp must be 16384 bytes')
    n, p = NAME.encode('utf-8'), PUBLISHER.encode('utf-8')
    for i in (0, 1):   # 0 AmericanEnglish, 1 BritishEnglish
        o = i * SLOT
        d[o:o + SLOT] = b'\0' * SLOT
        d[o:o + len(n)] = n
        d[o + 0x200:o + 0x200 + len(p)] = p
    return bytes(d)

def dilate(m, r):   # square dilation by r pixels (m: bool array)
    img = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * r + 1))
    return np.asarray(img) > 0

def blur(a, radius):
    return np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius)), dtype=np.float32) / 255

def build_icon(src):
    im = Image.open(src).convert('RGB')
    if im.size != (256, 256): sys.exit('icon must be 256x256')
    A = np.asarray(im).astype(np.float32); H, W = A.shape[:2]
    g = np.asarray(im.convert('L')).astype(np.int32)
    def text(y0, y1, x0=40, x1=220):
        m = np.zeros((H, W), bool); m[y0:y1, x0:x1] = g[y0:y1, x0:x1] > 185; return m
    ja_d, en_d = dilate(text(217, 230), 2), dilate(text(229, 241), 2)   # Japanese line, English line (+outline)
    both = dilate(ja_d | en_d, 1)
    sh = np.concatenate([A, A[::-1]], 0)[27:27 + H]                      # clean artwork from below (reflected at the edge)
    al = np.clip(blur(both, 1.1), 0, 1)[..., None]
    out = A * (1 - al) + sh * al
    ys, xs = np.where(en_d); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    sc = 1.12; w2, h2 = round((x1 - x0) * sc), round((y1 - y0) * sc)
    spr = np.asarray(Image.fromarray(A[y0:y1, x0:x1].astype(np.uint8)).resize((w2, h2), Image.LANCZOS), dtype=np.float32)
    a = np.asarray(Image.fromarray((blur(en_d, 0.6)[y0:y1, x0:x1] * 255).astype(np.uint8)).resize((w2, h2), Image.LANCZOS), dtype=np.float32)[..., None] / 255
    X, Y = (W - w2) // 2, 221
    out[Y:Y + h2, X:X + w2] = out[Y:Y + h2, X:X + w2] * (1 - a) + spr * a
    return Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8))

def main():
    if len(sys.argv) < 3: sys.exit(__doc__)
    nacp, icon = sys.argv[1], sys.argv[2]
    out = sys.argv[3] if len(sys.argv) > 3 else 'HomeMenu_EN'
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'control.nacp'), 'wb').write(build_nacp(nacp))
    im = build_icon(icon)
    for n in ('icon_AmericanEnglish.dat', 'icon_BritishEnglish.dat'):
        im.save(os.path.join(out, n), 'JPEG', quality=92, subsampling=0)
    print('wrote control.nacp, icon_AmericanEnglish.dat, icon_BritishEnglish.dat to', out)

if __name__ == '__main__':
    main()

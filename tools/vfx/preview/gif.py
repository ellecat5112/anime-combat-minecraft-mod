#!/usr/bin/env python3
"""Join the preview's PNG frames into a looping GIF: gif.py frames_dir out.gif"""
import glob, sys
from PIL import Image
frames = [Image.open(f).convert('RGB') for f in sorted(glob.glob(sys.argv[1] + '/f*.png'))]
pal = [f.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG) for f in frames]
pal[0].save(sys.argv[2], save_all=True, append_images=pal[1:], duration=50, loop=0, optimize=True, disposal=1)

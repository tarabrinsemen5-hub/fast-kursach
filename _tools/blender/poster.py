"""Уменьшает рендеры и сохраняет постеры первого экрана."""
import sys, os
from PIL import Image

desk, mob = sys.argv[1], sys.argv[2]
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'hero')
for src, name, size in [(desk, 'poster.webp', (1920, 1080)), (mob, 'poster-m.webp', (720, 1440))]:
    im = Image.open(src).convert('RGB').resize(size, Image.LANCZOS)
    im.save(os.path.join(out, name), 'WEBP', quality=84, method=6)
    print(name, os.path.getsize(os.path.join(out, name)) // 1024, 'KB')

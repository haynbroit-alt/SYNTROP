#!/usr/bin/env python3
"""Recrée icon-192.png et icon-512.png (Pillow). Les PNG sont servis en ligne ;
le connecteur GitHub ne pousse que du texte, d'où ce générateur dans le dépôt."""
from PIL import Image, ImageDraw
for size in (192, 512):
    im = Image.new("RGB", (size, size), (7, 11, 20)); d = ImageDraw.Draw(im)
    d.ellipse([size*.24, size*.24, size*.76, size*.76], fill=(49, 87, 201))
    d.ellipse([size*.4, size*.4, size*.6, size*.6], fill=(245, 200, 107))
    im.save(f"icon-{size}.png")
print("icônes recréées")

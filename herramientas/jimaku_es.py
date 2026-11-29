# -*- coding: utf-8 -*-
"""(claude1, 27-11-2026) PRESENTACIÓN DE PERSONAJE de las escenas (auth_telop_en.par: ifc_jimaku_*_en.dds), pedida por
el usuario el 27-11 («si solo es una imagen sobrepuesta va perfecto y se cambia como los demás»). La de Watase se quedó en
inglés: estaba prevista en imagenes_extra.py (modo «pincel») pero nunca se hizo.
- El NOMBRE (renglón de arriba) se deja con los píxeles del juego, sin tocar.
- El CARGO (abajo) se borra y se escribe en español con Knewave (herramientas/fuentes_img, la letra de pincel más parecida
  de las que hay: comparadas en fuentes_prueba.png), rojo del original, borde blanco y sombra oscura suave, cada renglón
  centrado donde estaba el inglés y sin pasar de su ancho.
- Textura igual que la original: 1024x256 DXT5 sin mipmaps (texconv).
  python jimaku_es.py <dds original> <salida.dds> <revision.png>
"""
import os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FUENTE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fuentes_img', 'Knewave-Regular.ttf')
TEXCONV = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'texconv', 'texconv.exe')
TEXTOS = {'ifc_jimaku_watase_en': ['CAPITÁN DE LA ALIANZA OMI,', 'PATRIARCA DE LA FAMILIA WATASE']}
ROJO, BLANCO = (115, 17, 17), (236, 236, 236)
CORTE = 128          # y: arriba el nombre (29-121), abajo el cargo (136-244)
X = 4                # se dibuja a 4x y se reduce (bordes suaves)


def renglones_originales(a):
    """(x0, x1, y0, y1) de cada renglón del cargo en el original (las dos bandas se tocan: se parten por la mitad)."""
    al = a[CORTE:, :, 3] > 40
    ys = np.where(al.any(1))[0] + CORTE
    y0, y1 = ys.min(), ys.max(); m = (y0 + y1) // 2
    out = []
    for a0, a1 in ((y0, m), (m + 1, y1)):
        xs = np.where((a[a0:a1 + 1, :, 3] > 40).any(0))[0]
        out.append((xs.min(), xs.max(), a0, a1))
    return out


def dibujar(renglones, cajas):
    W, H = 1024 * X, (256 - CORTE) * X
    fill = Image.new('L', (W, H), 0); borde = Image.new('L', (W, H), 0)
    tam = 200
    while True:   # el mismo cuerpo para los dos renglones: el mayor que quepa en las dos cajas
        ft = ImageFont.truetype(FUENTE, tam)
        ok = all(ft.getlength(r) + 10 * X <= (c[1] - c[0]) * X for r, c in zip(renglones, cajas))
        alto = ft.getbbox('H')[3] - ft.getbbox('H')[1]
        if ok and alto <= (cajas[0][3] - cajas[0][2] - 12) * X: break
        tam -= 2
    for r, c in zip(renglones, cajas):
        cx = (c[0] + c[1]) / 2 * X; cy = ((c[2] + c[3]) / 2 - CORTE) * X
        bb = ft.getbbox(r, anchor='ls'); w = bb[2] - bb[0]
        x = cx - w / 2 - bb[0]; base = cy + alto / 2
        ImageDraw.Draw(borde).text((x, base), r, font=ft, anchor='ls', fill=255, stroke_width=5 * X, stroke_fill=255)
        ImageDraw.Draw(fill).text((x, base), r, font=ft, anchor='ls', fill=255)
    sombra = borde.filter(ImageFilter.MaxFilter(2 * X + 1)).filter(ImageFilter.GaussianBlur(3 * X))
    capa = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    capa.alpha_composite(Image.merge('RGBA', (*(Image.new('L', (W, H), 15),) * 3, sombra.point(lambda v: int(v * 0.7)))))
    capa.alpha_composite(Image.merge('RGBA', (*(Image.new('L', (W, H), v) for v in BLANCO), borde)))
    capa.alpha_composite(Image.merge('RGBA', (*(Image.new('L', (W, H), v) for v in ROJO), fill)))
    return capa.resize((1024, 256 - CORTE), Image.LANCZOS), tam / X


def main(orig, salida, revision):
    nombre = os.path.basename(orig)[:-4]
    im = Image.open(orig).convert('RGBA'); a = np.asarray(im)
    cajas = renglones_originales(a)
    nuevo = np.array(a); nuevo[CORTE:] = 0
    abajo, tam = dibujar(TEXTOS[nombre], cajas)
    out = Image.fromarray(nuevo); out.alpha_composite(abajo, (0, CORTE))
    tmp = tempfile.mkdtemp(prefix='jimaku_'); png = os.path.join(tmp, nombre + '.png'); out.save(png)
    subprocess.run([TEXCONV, '-nologo', '-y', '-f', 'BC3_UNORM', '-m', '1', '-o', tmp, png], check=True,
                   stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    os.makedirs(os.path.dirname(os.path.abspath(salida)), exist_ok=True)
    os.replace(os.path.join(tmp, nombre + '.dds'), salida)
    # revisión: original arriba, español abajo, sobre fondo gris
    rv = Image.new('RGBA', (1024, 512), (60, 60, 60, 255))
    rv.alpha_composite(im, (0, 0)); rv.alpha_composite(Image.open(salida).convert('RGBA'), (0, 256))
    rv.convert('RGB').save(revision)
    print(nombre, 'cajas', cajas, 'cuerpo', round(tam), '->', salida)


if __name__ == '__main__':
    main(*sys.argv[1:4])

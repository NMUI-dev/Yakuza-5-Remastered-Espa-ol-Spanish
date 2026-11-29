# -*- coding: utf-8 -*-
"""(claude1, 27-11-2026) CORTES en TODAS las cinemáticas (pedido del usuario: «revisa cada cinemática para ver si no se
corta texto»). Para cada subtítulo de auth/subtitle.par mira:
  1. BYTES: el juego enseña solo 128 bytes por subtítulo (tildes y ñ = 2): visto en A1040 «hace mucho t» (27-11).
  2. ANCHO: el renglón más ancho en píxeles con la letra del juego (sd_hankaku.dds, medida de ancho_menus_y5.py de
     claude2) contra el renglón inglés más ancho de TODAS las escenas: más ancho que eso el juego nunca pintó nada.
  3. RENGLONES: más renglones que el inglés de esa misma frase.
  python cortes_subtitulos.py <subtitle.par del mod> <subtitle.par original>   -> lista y resumen
"""
import os, re, subprocess, sys, tempfile, shutil
import numpy as np
from PIL import Image

PARTOOL = r'C:\Mods\yakuza5\entrega_v110\Herramientas para traduccion\programas\ParTool\ParTool.exe'
FUENTE = r'C:\Mods\yakuza5\trabajo\fuente\add\font_hd_en\gothic_en\sd_hankaku.dds'
a = np.asarray(Image.open(FUENTE).convert('RGBA'))[..., 3]
ANCHO = {}
for i in range(256):
    x, y = (i % 16) * 16, (i // 16) * 32
    col = np.where(a[y:y + 32, x:x + 16].max(0) > 60)[0]
    ANCHO[i + 0x20] = (col.max() - col.min() + 1 + 2) if len(col) else 6


def px(ren):
    return sum(ANCHO.get(ord(c), 16) for c in re.sub(r'<[^>]*>', '', ren))


def filas(p):
    t = open(p, 'rb').read().decode('utf-16')
    out = []
    for m in re.finditer(r'(?:^|\r\n)(\d+)\t(\d+)\t("(?:[^"]|"")*"|[^\t]*)', t, re.S):
        s = m.group(3)
        if s.startswith('"'): s = s[1:-1].replace('""', '"')
        out.append(s)
    return out


def main(mod, orig):
    tmp = tempfile.mkdtemp(prefix='cortes_')
    try:
        for n, p in (('m', mod), ('o', orig)):
            subprocess.run([PARTOOL, 'extract', p, os.path.join(tmp, n)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, check=True)
        pares = []
        for f in sorted(os.listdir(os.path.join(tmp, 'o'))):
            for es, en in zip(filas(os.path.join(tmp, 'm', f)), filas(os.path.join(tmp, 'o', f))): pares.append((f[:-4], en, es))
        tope = max(px(r) for _, en, _ in pares for r in en.split('\n'))
        print('subtítulos:', len(pares), '| renglón inglés más ancho de todo el juego:', tope, 'px')
        malos = {'BYTES': [], 'ANCHO': [], 'RENGLONES': []}
        for e, en, es in pares:
            if len(es.encode('utf-8')) > 128: malos['BYTES'].append((e, len(es.encode('utf-8')), es))
            w = max(px(r) for r in es.split('\n'))
            if w > tope: malos['ANCHO'].append((e, w, es))
            if es.count('\n') > en.count('\n'): malos['RENGLONES'].append((e, es.count('\n') + 1, es))
        for k, v in malos.items():
            print(f'{k}: {len(v)}')
            for e, n, s in sorted(v, key=lambda x: -x[1])[:40]: print(f'   {e} {n} | ' + s.replace('\n', ' / '))
        return malos, tope
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main(*sys.argv[1:3])

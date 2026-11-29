# -*- coding: utf-8 -*-
r"""(claude1, 28-11-2026) Pedido del usuario: a los personajes ya CONFIRMADOS, ponerles la foto que él vio, como
referencia («así sabes a qué me refiero»). Las capturas de los confirmados NO se borran: se guardan en
C:\Mods\yakuza5\CAPTURAS_CONFIRMADAS_Y5\<nombre> (si la carpeta ya se borró, se rehacen desde los fotogramas del vídeo:
segundo / 2 + 1 = número de fotograma en trabajo/videos_tmp/<vídeo>/f). glosario_genero.py pone la 1.ª en la columna F
del glosario de claude1.
  python -X utf8 archivar_confirmados.py
"""
import json, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glosario_genero as GG

T = GG.T
DEST = r'C:\Mods\yakuza5\CAPTURAS_CONFIRMADAS_Y5'
PEND = r'C:\Mods\yakuza5\CAPTURAS_GENERO_Y5'
TMP = r'C:\Mods\yakuza5\trabajo\videos_tmp'
ARCH = os.path.join(T, 'capturas_confirmados.json')
PASO = 2


def carpeta_de(k):
    return os.path.join(DEST, re.sub(r'[^\w\- @]+', '_', k).replace(' @ ', '@'))


def main():
    import openpyxl
    cap = json.load(open(os.path.join(T, 'capturas.json'), encoding='utf-8'))
    arch = json.load(open(ARCH, encoding='utf-8')) if os.path.exists(ARCH) else {}
    num = json.load(open(os.path.join(T, 'carpetas.json'), encoding='utf-8'))
    conf = {str(r[0]) for r in openpyxl.load_workbook(GG.XLSX_CONF, data_only=True)['Personajes'].iter_rows(min_row=2, values_only=True) if r[0]}
    for k in conf:
        if k in cap and k not in arch: arch[k] = cap.pop(k)   # confirmado en esta vuelta
    os.makedirs(DEST, exist_ok=True)
    hechos = 0; faltan = []
    for k, v in arch.items():
        if not v.get('n'): continue
        d = carpeta_de(k); os.makedirs(d, exist_ok=True)
        vieja = os.path.join(PEND, '%03d' % num[k]) if k in num else None
        imgs = []
        for i, x in enumerate(v['capturas'], 1):
            q = os.path.join(d, f'{i}.jpg')
            if not os.path.exists(q):
                src = os.path.join(vieja, f'{num[k]:03d}_{i}.jpg') if vieja else None
                if not (src and os.path.exists(src)):
                    vid = re.search(r'v=([\w-]+)', x['url']).group(1)
                    src = os.path.join(TMP, vid, 'f', '%05d.jpg' % (x['seg'] // PASO + 1))
                if os.path.exists(src): shutil.copy(src, q)
                else: faltan.append((k, i)); continue
            imgs.append(q)
        # la de referencia: la primera con su nombre en pantalla, si no la primera
        orden = sorted(range(len(v['capturas'])), key=lambda i: not v['capturas'][i].get('nombre_visto'))
        v['foto_referencia'] = next((os.path.join(d, f'{i + 1}.jpg') for i in orden if os.path.exists(os.path.join(d, f'{i + 1}.jpg'))), None)
        v['carpeta_confirmada'] = d
        lin = [f'{k} (CONFIRMADO por el usuario)', '']
        for i, x in enumerate(v['capturas'], 1):
            lin.append(f'{i}. {"SALE SU NOMBRE" if x.get("nombre_visto") else "sin su nombre"} | {x["url"]}&t={x["seg"]}s')
            if x.get('texto'): lin.append(f'   frase en pantalla: «{x["texto"]}»')
        open(os.path.join(d, 'LEEME.txt'), 'w', encoding='utf-8').write('\n'.join(lin) + '\n')
        if vieja and os.path.isdir(vieja): shutil.rmtree(vieja)   # ya no está en el glosario del usuario
        hechos += 1
    json.dump(arch, open(ARCH, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(cap, open(os.path.join(T, 'capturas.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(hechos, 'confirmados con foto de referencia en', DEST, '| imágenes que no pude recuperar:', faltan)


if __name__ == '__main__':
    main()

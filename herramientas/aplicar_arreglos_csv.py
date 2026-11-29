# -*- coding: utf-8 -*-
r"""(claude1, 29-11-2026) Aplica al textos.csv de entrega_en_curso los arreglos de un .json de trabajo/genero_cine_2711
(formato: {"<id del textos.csv>": ["texto que debe estar", "texto nuevo", "quién y por qué"], "_que": ...}).
Toca SOLO la celda «espanol» de esas filas, en el texto del archivo (el resto queda byte a byte igual), y antes guarda
la copia textos.csv.antes_<nombre del json>. Se niega si una fila no tiene el texto esperado (o lo tiene más de una vez).
  python -I -X utf8 aplicar_arreglos_csv.py arreglos_dialogos.json [--probar]
"""
import csv, io, json, os, re, shutil, sys

CSV = r'C:\Mods\yakuza5\entrega_en_curso\Herramientas para traduccion\trabajo\textos.csv'
D = r'C:\Mods\yakuza5\trabajo\genero_cine_2711'


def main(nombre, probar):
    arr = {k: v for k, v in json.load(open(os.path.join(D, nombre), encoding='utf-8')).items() if not k.startswith('_')}
    # «escena:uidXXXX» (arreglos_nombres.json) are not csv rows: they live in trabajo/nombres_por_escena.json; only checked
    esc = {k: v for k, v in arr.items() if k.startswith('escena:')}; arr = {k: v for k, v in arr.items() if k not in esc}
    if esc:
        npe = json.load(open(os.path.join(os.path.dirname(CSV), 'nombres_por_escena.json'), encoding='utf-8'))
        for k, (a, b, c) in esc.items():
            uid = k.split(':', 1)[1]
            if not any(uid in clave and v == b for clave, v in npe.items()): sys.exit(f'ALTO: {k} -> {b} no está en nombres_por_escena.json')
        print(f'{len(esc)} nombres por escena: ya están en nombres_por_escena.json')
    raw = open(CSV, 'rb').read(); bom = raw.startswith(b'\xef\xbb\xbf'); txt = raw.decode('utf-8-sig')
    # where each row starts: «<id>;» at the start of a line (ids are only digits; a cell with newlines never starts so)
    starts = [(m.group(1), m.start()) for m in re.finditer(r'(?m)^"?(\d+)"?;', txt)]   # (the ids are written quoted: "17890";)
    pos = {k: (a, starts[i + 1][1] if i + 1 < len(starts) else len(txt)) for i, (k, a) in enumerate(starts)}
    rows = {r['id']: r for r in csv.DictReader(io.StringIO(txt), delimiter=';')}
    cambios = []
    for k, (antes, ahora, quien) in arr.items():
        if k not in pos or k not in rows: sys.exit(f'ALTO: no hay fila {k}')
        esp = rows[k]['espanol']
        if esp.count(antes) != 1: sys.exit(f'ALTO: fila {k}: el texto esperado sale {esp.count(antes)} veces en «espanol»: {antes!r}')
        a, b = pos[k]; seg = txt[a:b]
        enc = antes.replace('"', '""')   # (inside a quoted cell a " is written twice)
        if seg.count(enc) != 1: sys.exit(f'ALTO: fila {k}: el texto esperado sale {seg.count(enc)} veces en la fila (no solo en «espanol»)')
        cambios.append((a, b, seg, seg.replace(enc, ahora.replace('"', '""'), 1), k, antes, ahora, quien))
    print(f'{len(cambios)} arreglos de {nombre}: todos encajan')
    if probar: return
    shutil.copyfile(CSV, CSV + '.antes_' + os.path.splitext(nombre)[0])
    for a, b, seg, nuevo, *_ in sorted(cambios, reverse=True):
        txt = txt[:a] + nuevo + txt[b:]
    open(CSV, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + txt.encode('utf-8'))
    # check: read again, every row changed as asked, the others untouched
    nuevos = {r['id']: r for r in csv.DictReader(io.StringIO(txt), delimiter=';')}
    mal = [k for k, (x, y, z) in arr.items() if nuevos[k]['espanol'] != rows[k]['espanol'].replace(x, y, 1)]
    otros = sum(1 for k in rows if k not in arr and nuevos.get(k) != rows[k])
    print(f'aplicado: {len(arr) - len(mal)} bien, {len(mal)} mal; filas que no debían cambiar y cambiaron: {otros}; copia: textos.csv.antes_{os.path.splitext(nombre)[0]}')
    if mal or otros: sys.exit(1)


if __name__ == '__main__':
    main(sys.argv[1], '--probar' in sys.argv)

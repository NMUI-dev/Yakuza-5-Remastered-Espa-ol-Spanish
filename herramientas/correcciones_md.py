# -*- coding: utf-8 -*-
"""(claude1, 27-11-2026) Escribe la LISTA DE CORRECCIONES EN CURSO del Yakuza 5 (pedido del usuario: «ve anotando las
correcciones») a partir de los .json de arreglos de trabajo/genero_cine_2711 (fuente única: no se escribe a mano).
  python correcciones_md.py   -> yakuza5/trabajo/genero_cine_2711/CORRECCIONES_EN_CURSO.md
"""
import json, os, datetime
D = r'C:\Mods\yakuza5\trabajo\genero_cine_2711'
PARTES = [('arreglos_escenas.json', 'Subtítulos de escena (cinemáticas)', 'aplicado en entrega_en_curso'),
          ('arreglos_dialogos.json', 'Diálogos (conversaciones)', 'aplicado en entrega_en_curso el 29-11'),
          ('arreglos_nombres.json', 'Nombres de quien habla (según su sexo y por escena)', 'aplicado en entrega_en_curso el 29-11'),
          ('arreglos_cortes.json', 'Ancho de subtítulos (renglones partidos)', 'aplicado en entrega_en_curso el 29-11'),
          ('arreglos_neutras.json', 'Frases en NEUTRO (personajes sin sexo confirmado)', 'aplicado en entrega_en_curso el 29-11'),
          ('arreglos_extra_2911.json', 'Arreglos sueltos vistos al poner los neutros', 'aplicado en entrega_en_curso el 29-11'),
          ('arreglos_imagenes.json', 'Imágenes (rótulos y presentaciones)', 'aplicado en entrega_en_curso el 27-11')]
out = ['# Yakuza 5: correcciones en curso (sin versión todavía)', '',
       'Se numera la versión cuando terminemos todo (pedido del usuario, 27-11-2026). Generado por '
       'herramientas/correcciones_md.py el ' + datetime.datetime.now().strftime('%d-%m-%Y %H:%M') + '.', '']
total = 0
for f, titulo, estado in PARTES:
    p = os.path.join(D, f)
    if not os.path.exists(p): continue
    d = {k: v for k, v in json.load(open(p, encoding='utf-8')).items() if not k.startswith('_')}
    total += len(d)
    out += [f'## {titulo}: {len(d)} ({estado})', '', '| id | antes | ahora | quién / por qué |', '|---|---|---|---|']
    for k, (a, b, c) in d.items():
        out.append(f'| {k} | {a} | {b} | {c} |'.replace('\n', ' / '))
    out.append('')
out.insert(4, f'**Total: {total} correcciones.**')
open(os.path.join(D, 'CORRECCIONES_EN_CURSO.md'), 'w', encoding='utf-8').write('\n'.join(out))
print(total, 'correcciones ->', os.path.join(D, 'CORRECCIONES_EN_CURSO.md'))

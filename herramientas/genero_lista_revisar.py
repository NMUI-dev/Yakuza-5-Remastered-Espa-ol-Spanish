# -*- coding: utf-8 -*-
"""(claude1, 27-11-2026) Lista para revisar A MANO las frases de genero_dialogos.py con un estado dado (CHOCA, ?...),
una por frase distinta, con las filas del textos.csv, quién la dice/oye en cada sitio y las 3 líneas de antes.
  python genero_lista_revisar.py <dialogos.json> <textos.csv> <estado> <salida.txt>
"""
import json, collections, csv, sys
it = json.load(open(sys.argv[1], encoding='utf-8'))
filas = list(csv.DictReader(open(sys.argv[2], encoding='utf-8-sig', newline=''), delimiter=';'))
estado = sys.argv[3]
norm = lambda t: t.replace('\r\n', '\n').replace('\r', '\n')
por_en = collections.defaultdict(list)
for r in filas: por_en[norm(r['ingles'])].append(r)
g = collections.OrderedDict()
for x in it: g.setdefault(x['en'], []).append(x)
out = []; n = 0
for en, xs in g.items():
    if not any(x['estado'] == estado for x in xs): continue
    n += 1
    rows = por_en.get(norm(en), [])
    pers = collections.Counter((x['persona'], x['genero_persona'], x['forma'], x['genero_forma'], x['estado']) for x in xs)
    out.append(f"### {n} ids={[r['id'] + '(' + r['donde'].split(' | ')[0] + ',x' + r['veces'] + ')' for r in rows]}")
    out.append('EN: ' + en.replace('\n', ' / '))
    out.append('ES: ' + xs[0]['es'].replace('\n', ' / '))
    for k, v in pers.items(): out.append(f'   {v}x persona={k[0]}({k[1]}) forma «{k[2]}»({k[3]}) {k[4]}')
    x = [y for y in xs if y['estado'] == estado][0]
    for q, a in zip(x['quien_antes'], x['antes']): out.append(f'      antes [{q}] {a[:110]}'.replace('\n', ' / '))
    out.append(f"      >> [{x['habla']}] (oye {x['oye']} {x.get('oye_como', '')}; en la charla: {', '.join(x['gente'][:8])}) {x['archivo'][-16:]}")
    for q, a in zip(x.get('quien_despues', []), x.get('despues', [])): out.append(f'      después [{q}] {a[:110]}'.replace('\n', ' / '))
open(sys.argv[4], 'w', encoding='utf-8').write('\n'.join(out))
print(n, 'frases ->', sys.argv[4])

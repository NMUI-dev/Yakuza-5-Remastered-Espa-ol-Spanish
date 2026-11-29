# -*- coding: utf-8 -*-
r"""(claude1, 29-11-2026) Pedido del usuario: «poner diálogos neutrales a los PJ que faltan» (los 120 sin confirmar del
GLOSARIO_GENERO_Y5.xlsx). Saca las frases con género de esos personajes (de trabajo/genero_cine_2711/dialogos.json)
que el INGLÉS no marca (sin ma'am, sir, Woman, Man... en la frase ni en el nombre): esas se pasan a forma neutra.
Las que el inglés marca se dejan como están (el género sale del original).
  python -X utf8 neutras_pendientes.py   -> trabajo/genero_cine_2711/neutras_pendientes.json (id del textos.csv, contexto)
"""
import csv, json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glosario_genero as g

G = os.path.join('C:' + os.sep, 'Mods', 'yakuza5', 'trabajo', 'genero_cine_2711')
CSV = os.path.join('C:' + os.sep, 'Mods', 'yakuza5', 'entrega_en_curso', 'Herramientas para traduccion', 'trabajo', 'textos.csv')
# words in the ENGLISH that already say if it is a man or a woman
MARCA = re.compile(r"\b(ma'?am|sir|mister|mr|mrs|ms|miss|lady|ladies|gentlem[ae]n|madam|woman|women|man|men|girl|gal|boy|guy|"
                   r"lad|lass|son|daughter|mother|father|mom|dad|brother|sister|bro|sis|he|she|him|her|his|hers|king|queen|"
                   r"princess|prince|wife|husband|boyfriend|girlfriend|grandpa|grandma|uncle|aunt|old-timer|dude)\b", re.I)


def main():
    pend = {k for k, v in g.leer(g.XLSX).items() if not v[1]}
    d = json.load(open(os.path.join(G, 'dialogos.json'), encoding='utf-8'))
    rows = list(csv.DictReader(open(CSV, encoding='utf-8-sig', newline=''), delimiter=';'))
    por_en = collections.defaultdict(list)
    for r in rows:
        if r['donde'].startswith('msg |'): por_en[r['ingles'].replace('\r', '')].append(r)
    hechos = {k for f in ('arreglos_dialogos.json',) for k in json.load(open(os.path.join(G, f), encoding='utf-8')) if not k.startswith('_')}
    out, deja, sin_fila = {}, collections.Counter(), 0
    for x in d:
        if x['estado'] in ('neutra', 'plural'): continue
        uid = x['archivo'].split('/')[-1].split('.')[0]
        if not (x['persona'] in pend or f"{x['persona']} @ {uid}" in pend): continue
        if MARCA.search(x['en']) or MARCA.search(x['persona']): deja['el inglés ya marca el género'] += 1; continue
        cand = [r for r in por_en.get(x['en'].replace('\r', ''), []) if uid in r['donde']] or por_en.get(x['en'].replace('\r', ''), [])
        if not cand: sin_fila += 1; continue
        r = cand[0]
        if r['id'] in hechos: deja['ya corregida'] += 1; continue
        o = out.setdefault(r['id'], {'id': r['id'], 'veces': r['veces'], 'ingles': r['ingles'], 'espanol': r['espanol'],
                                     'palabra': [], 'quien': [], 'contexto': []})
        o['palabra'].append(x['forma']); o['quien'].append(f"habla {x['habla']}, oye {x['oye']}; sexo sin confirmar: {x['persona']}")
        o['contexto'].append({'antes': list(zip(x['quien_antes'], x['antes'])), 'despues': list(zip(x['quien_despues'], x['despues']))})
    json.dump(list(out.values()), open(os.path.join(G, 'neutras_pendientes.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'filas a poner en neutro: {len(out)} | se dejan: {dict(deja)} | sin fila en el csv: {sin_fila}')


if __name__ == '__main__':
    main()

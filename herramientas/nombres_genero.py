# -*- coding: utf-8 -*-
r"""(claude1, 28-11-2026) Regla del usuario: «cambia el NOMBRE de los PJ si es hombre o mujer, ejemplo bailarín/bailarina,
comprador/compradora». Busca los personajes CONFIRMADOS cuyo nombre en español (tabla de nombres de los .msg) tiene el
género contrario a su sexo y propone el nombre en el otro género. Las filas «Nombre @ uid» (una persona por escena) se
proponen POR ESCENA (trabajo/nombres_por_escena.json de la herramienta); las demás, cambiando la traducción general.
NO aplica nada: deja la lista para revisarla (trabajo/genero_cine_2711/nombres_genero.json).
  python -X utf8 nombres_genero.py
"""
import csv, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glosario_genero as GG

CSV = r'C:\Mods\yakuza5\entrega_en_curso\Herramientas para traduccion\trabajo\textos.csv'
MASC = re.compile(r'(?i)\b(el|un|del)\b|(?:o|os|or|ores|ero|eros|ano|ito|ón|ín)$')
FEM = re.compile(r'(?i)\b(la|una)\b|(?:a|as|ora|oras|era|eras|ana|ita|ona|ina|esa|isa|triz)$')
NEUTRO_FINAL = ('ante', 'ente', 'ista', 'e', 'al', 'il', 'ar', 'ez', 'z', 'l')


def genero_palabra(w):
    w = w.lower()
    if w in ('el', 'un', 'del'): return 'H'
    if w in ('la', 'una'): return 'M'
    if re.search(r'(ora|oras|era|eras|ana|ita|ona|ina|esa|isa|triz|a|as)$', w) and not w.endswith(('ista', 'ía', 'día')): return 'M'
    if re.search(r'(or|ores|ero|eros|ano|ito|ón|ín|o|os)$', w): return 'H'
    return None


def girar(w, a):
    """La palabra en el género a ('H' o 'M')."""
    l = w
    if a == 'M':
        for x, y in (('ores', 'oras'), ('or', 'ora'), ('ón', 'ona'), ('ín', 'ina'), ('os', 'as'), ('o', 'a'), ('el', 'la'), ('un', 'una'), ('del', 'de la')):
            if l.lower().endswith(x) and (len(l) > len(x) or x in ('el', 'un', 'del')): return l[:len(l) - len(x)] + y if l.lower() != x else y
    else:
        for x, y in (('oras', 'ores'), ('ora', 'or'), ('ona', 'ón'), ('ina', 'ín'), ('as', 'os'), ('a', 'o'), ('la', 'el'), ('una', 'un')):
            if l.lower().endswith(x) and (len(l) > len(x) or x in ('la', 'una')): return l[:len(l) - len(x)] + y if l.lower() != x else y
    return w


def main():
    import openpyxl
    csv.field_size_limit(10 ** 8)
    nom = {}
    for r in csv.DictReader(open(CSV, encoding='utf-8-sig', newline=''), delimiter=';'):
        if r['donde'].startswith('extra-nom') and r['espanol'].strip(): nom.setdefault(r['ingles'].strip(), (r['id'], r['espanol'].strip()))
    out = []
    for ruta in (GG.XLSX_CONF,):
        for r in openpyxl.load_workbook(ruta, data_only=True)['Personajes'].iter_rows(min_row=2, values_only=True):
            if not r[0] or r[2] not in ('H', 'M') or not str(r[3] or '').lower().startswith('s'): continue
            k = str(r[0]); n, conv = (k.split(' @ ') + [None])[:2]
            if n not in nom: continue
            fid, es = nom[n]
            pal = es.split()
            gs = [genero_palabra(w) for w in pal]
            if r[2] not in gs and any(g and g != r[2] for g in gs):   # tiene género y es el contrario
                nuevo = ' '.join(girar(w, r[2]) if genero_palabra(w) and genero_palabra(w) != r[2] else w for w in pal)
                out.append({'fila': k, 'sexo': r[2], 'ingles': n, 'espanol': es, 'propuesta': nuevo, 'id_csv': fid,
                            'por_escena': bool(conv), 'conversacion': conv})
    json.dump(out, open(os.path.join(GG.T, 'nombres_genero.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for x in out: print(f"{x['sexo']} {x['fila']}: «{x['espanol']}» -> «{x['propuesta']}»{' (solo en ' + x['conversacion'] + ')' if x['por_escena'] else ''}")
    print(len(out), 'nombres con el género contrario ->', os.path.join(GG.T, 'nombres_genero.json'))


if __name__ == '__main__':
    main()

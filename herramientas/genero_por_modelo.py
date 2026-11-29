# -*- coding: utf-8 -*-
"""(claude1, 27-11-2026) Sexo de cada fila del glosario por el MODELO 3D de sus conversaciones (modelo_por_conversacion.py).
Para cada conversación donde habla el personaje:
  1) si un modelo lleva su nombre (c_aw_cb02_KAGUYA para Kaguya) -> ese;
  2) si no: quitando protagonistas y modelos con nombre de OTRO que habla, si queda un solo personaje que no es
     protagonista y todos los modelos que quedan son del mismo sexo -> ese sexo.
Suma los votos de todas sus conversaciones. Se comprueba contra los ya confirmados (por el usuario o automáticos).
  python -X utf8 genero_por_modelo.py  -> trabajo/genero_cine_2711/genero_por_modelo.json + aciertos en pantalla
"""
import collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glosario_genero as GG
from modelo_por_conversacion import sexo

T = GG.T
PROTA = {'Kiryu', 'Saejima', 'Akiyama', 'Shinada', 'Haruka', 'Player'}
PROTA_MOD = re.compile(r'kiryu|saejima|akiyama|sinada|shinada|haruka|_hal_|^c_cw_hal', re.I)


def tokens(n):
    """Trozos del nombre que pueden salir en el nombre del modelo (Kaguya -> kaguya; «Daddy Papa» -> daddy, papa)."""
    return [t.lower() for t in re.findall(r'[A-Za-z]{4,}', n) if t.lower() not in {'staff', 'woman', 'young', 'girl', 'lady',
            'with', 'from', 'that', 'looks', 'like', 'guest', 'member', 'manager', 'owner', 'clerk', 'customer'}]


def propios(n, ms, otros):
    """Modelos que llevan el nombre de n. Solo cuentan los trozos del nombre que NO son de otro que habla en la escena
    (27-11: «Masao's Mother» cogía el modelo de Masao, su hijo, por «masao»)."""
    ajenos = {t for o in otros for t in tokens(o)}
    tk = [t for t in tokens(n) if t not in ajenos]
    return [x for x in ms if any(t in x.lower() for t in tk)]


def main():
    mods = json.load(open(os.path.join(T, 'modelos_conversacion.json'), encoding='utf-8'))
    it = json.load(open(os.path.join(T, 'dialogos.json'), encoding='utf-8'))
    gente = collections.defaultdict(set)
    for x in it: gente[os.path.basename(x['archivo'])[:-4]] |= set(x['gente'])
    import openpyxl
    filas = {str(r[0]): r for ws in GG.hojas() for r in ws.iter_rows(min_row=2, values_only=True) if r[0]}   # los dos glosarios
    out = {}
    for k, r in filas.items():
        n, conv = (k.split(' @ ') + [None])[:2]
        if n == 'Player': continue
        convs = [conv] if conv else [c for c, g in gente.items() if n in g]
        votos = collections.Counter(); pruebas = []; escena = []; unicos = []
        for c in convs:
            m = mods.get(c)
            if not m: continue
            ms = [x for x in m['modelos'] if not PROTA_MOD.search(x)]
            if ms and len(escena) < 4:
                escena.append(c + ' (' + m['zona'] + '): ' + ', '.join(x + ' = ' + {'H': 'hombre', 'M': 'mujer'}.get(sexo(x), '?') for x in ms[:6]))
            otros = [g for g in gente[c] if g not in PROTA and g != n]
            unicos.append(ms[0] if len(ms) == 1 else None)
            propio = propios(n, ms, otros)
            if propio:
                s = {sexo(x) for x in propio} - {'?'}
                if len(s) == 1: votos[s.pop()] += 2; pruebas.append(f'{c}: modelo con su nombre {propio[0]}')
                continue
            ms2 = [x for x in ms if not any(t in x.lower() for o in otros for t in tokens(o))]
            if not otros and ms2:
                s = {sexo(x) for x in ms2} - {'?'}
                if len(s) == 1 and all(sexo(x) != '?' for x in ms2):
                    votos[s.pop()] += 1; pruebas.append(f'{c}: único que habla aparte del protagonista; modelo(s) {", ".join(ms2[:3])}')
        su = {sexo(x) for x in unicos} if unicos and all(unicos) else set()
        unico = su.pop() if len(su) == 1 else None
        if votos or escena:
            g = 'H' if votos['H'] > votos['M'] else 'M' if votos['M'] > votos['H'] else '?'
            out[k] = {'genero': g if votos and not (votos['H'] and votos['M']) else '?', 'votos': dict(votos), 'pruebas': pruebas[:4], 'escena': escena,
                      'unico': unico if unico in ('H', 'M') else None, 'unico_modelo': unicos[0] if unico in ('H', 'M') else ''}
    json.dump(out, open(os.path.join(T, 'genero_por_modelo.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # comprobación contra lo confirmado
    ok = mal = 0; malos = []
    for k, v in out.items():
        r = filas[k]
        if str(r[3] or '').lower().startswith('s') and v['genero'] in 'HM' and r[2] in ('H', 'M'):
            if v['genero'] == r[2]: ok += 1
            else: mal += 1; malos.append((k, r[2], v))
    print('con modelo (deciden):', sum(1 for v in out.values() if v['genero'] in 'HM'), '| con escena:', len(out), 'filas | contra confirmados: acierta', ok, 'falla', mal)
    for k, g, v in malos: print('  FALLA', k, 'confirmado', g, '| modelo', v['genero'], v['votos'], v['pruebas'][:2])
    dud = [k for k, r in filas.items() if not str(r[3] or '').lower().startswith('s') and k != 'Player']
    res = collections.Counter(out[k]['genero'] if k in out else 'sin modelo' for k in dud)
    print('dudosos', len(dud), '->', dict(res))
    cambia = [(k, filas[k][2], out[k]['genero']) for k in dud if k in out and out[k]['genero'] in 'HM' and filas[k][2] in 'HM' and out[k]['genero'] != filas[k][2]]
    print('dudosos donde el modelo CONTRADICE la propuesta:', cambia)


if __name__ == '__main__':
    main()

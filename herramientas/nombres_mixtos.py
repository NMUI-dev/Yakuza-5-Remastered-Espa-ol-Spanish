# -*- coding: utf-8 -*-
"""(claude1, 27-11-2026) Pedido del usuario: «hay modelos que como hombre y mujer comparten nombre; se tiene que traducir por
escena a los que comparten nombre». Busca los NOMBRES de hablante que en unas conversaciones tienen modelo de hombre y en
otras de mujer (según el modelo 3D de cada conversación, como genero_por_modelo.py), y los que el japonés de cada conversación
da de los dos sexos. Esos nombres tienen que ir UNA FILA POR CONVERSACIÓN en el glosario (glosario_genero.py los parte).
  python -X utf8 nombres_mixtos.py  -> trabajo/genero_cine_2711/nombres_mixtos.json
"""
import collections, json, os, pickle, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glosario_genero as GG
from modelo_por_conversacion import sexo
from genero_por_modelo import PROTA, PROTA_MOD, tokens, propios

T = GG.T


def sexo_en(c, n, mods, gente):
    """Sexo del personaje n en la conversación c por el modelo ('H', 'M' o None), con la regla de genero_por_modelo."""
    m = mods.get(c)
    if not m: return None
    ms = [x for x in m['modelos'] if not PROTA_MOD.search(x)]
    propio = propios(n, ms, [g for g in gente[c] if g not in PROTA and g != n])
    if propio:
        s = {sexo(x) for x in propio} - {'?'}
        return s.pop() if len(s) == 1 else None
    otros = [g for g in gente[c] if g not in PROTA and g != n]
    if otros or not ms: return None
    s = {sexo(x) for x in ms}
    return s.pop() if len(s) == 1 and '?' not in s else None


def main():
    mods = json.load(open(os.path.join(T, 'modelos_conversacion.json'), encoding='utf-8'))
    it = json.load(open(os.path.join(T, 'dialogos.json'), encoding='utf-8'))
    gente = collections.defaultdict(set)
    for x in it: gente[os.path.basename(x['archivo'])[:-4]] |= set(x['gente'])
    arch, _ = pickle.load(open(os.path.join(T, 'japones.pkl'), 'rb'))
    import genero_japones as J
    por_nombre = collections.defaultdict(dict)
    for c, g in gente.items():
        for n in g:
            if n in PROTA: continue
            s = sexo_en(c, n, mods, gente)
            dj = next((v for (a, m), v in arch.items() if m == n and os.path.basename(a)[:-4] == c), None)
            sj = J.decidir(dj['H'], dj['M']) if dj else '?'
            sj = sj if sj in ('H', 'M') else None
            # si el modelo y el japonés de ESTA escena chocan, no cuenta (27-11: Mama en un bar con solo un dependiente colocado)
            por_nombre[n][c] = {'modelo': s if not (s and sj and s != sj) else None, 'japones': sj,
                                'choca': bool(s and sj and s != sj)}
    mixtos = {}
    for n, cs in por_nombre.items():
        if len(cs) < 2: continue
        sm = {v['modelo'] for v in cs.values()} - {None}
        sj = {v['japones'] for v in cs.values()} - {None}
        if len(sm) > 1 or len(sj) > 1:
            mixtos[n] = {'por_modelo': sorted(sm), 'por_japones': sorted(sj), 'conversaciones': cs}
    json.dump(mixtos, open(os.path.join(T, 'nombres_mixtos.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(mixtos), 'nombres con escenas de hombre y de mujer ->', os.path.join(T, 'nombres_mixtos.json'))
    for n, v in sorted(mixtos.items()):
        cnt = collections.Counter(x['modelo'] or x['japones'] or '?' for x in v['conversaciones'].values())
        print(f"  {n}: {len(v['conversaciones'])} conversaciones | modelo {v['por_modelo']} japonés {v['por_japones']} | {dict(cnt)}")


if __name__ == '__main__':
    main()

# -*- coding: utf-8 -*-
"""(claude1, 28-11-2026) En cada frase de un .msg del Yakuza 5 hay funciones (16 bytes): tipo 2/7 = quién habla (índice en
la lista de nombres), 3/18 = ANIMACIÓN que se pone (nombre, p. ej. F_CAB_TLK_sitsofa_laugh_m), 3/50 = VOZ (cab_kaguya_w_01/...).
Idea: el prefijo de la animación dice el cuerpo de quien la hace (F_ = mujer, M_ = hombre, P_<prota>/HAL_ = protagonista).
Este programa lo MIDE contra los personajes ya confirmados y saca, por personaje, los prefijos de sus frases.
  python -X utf8 animacion_por_frase.py -> trabajo/genero_cine_2711/animacion_por_personaje.json + aciertos en pantalla
"""
import collections, glob, json, os, re, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import genero_dialogos as G, msg_y5, glosario_genero as GG

MSG = r'C:\Mods\yakuza5\trabajo\extraido\wdr_par_en_wdr\wdr_en\msg'
SAL = os.path.join(GG.T, 'animacion_por_personaje.json')


def cuerpo(anim):
    """'M' (F_...), 'H' (M_...), 'P' (P_..., HAL_...: protagonista) o None."""
    # (28-11) medido contra lo confirmado: F_CAB 0 H / 1878 M, F_SXY 0/108, F_YNG 0/49...; M_NML 140/1, M_KAW 35/0...
    # F_NML (13 H / 26 M) y P_ (224/46) los usan los dos sexos: NO cuentan.
    a = anim.upper()
    if a.startswith('F_NML') or a.startswith(('P_', 'HAL_')): return None
    if a.startswith('F_'): return 'M'
    if a.startswith('M_'): return 'H'
    return None


def main():
    por = collections.defaultdict(lambda: {'anim': collections.Counter(), 'voz': collections.Counter(), 'conv': collections.Counter()})
    for p in glob.glob(os.path.join(MSG, '*', '*.msg')):
        b = open(p, 'rb').read(); ne = G.nombres(b); _, regs = msg_y5.leer(b)
        c = os.path.basename(p)[:-4]
        for r in regs:
            i = G.hablante(r)
            q = ne[i] if i is not None and i != 0xFFFF and i < len(ne) else None
            if not q: continue
            for _, x in r['funcs']:
                if x[0] == 3 and x[1] in (18, 50):
                    v = struct.unpack('>H', x[8:10])[0]
                    if v < len(ne):
                        if x[1] == 18:
                            cu = cuerpo(ne[v])
                            if cu: por[q]['anim'][cu] += 1; por[(q, c)]['anim'][cu] += 1
                        else:
                            por[q]['voz'][ne[v].split('/')[0]] += 1
    out = {}
    for k, v in por.items():
        if isinstance(k, tuple): continue
        out[k] = {'anim': dict(v['anim']), 'voz': dict(v['voz'].most_common(3))}
    porconv = {f'{q} @ {c}': dict(v['anim']) for (k, v) in por.items() if isinstance(k, tuple) for q, c in [k]}
    json.dump({'nombre': out, 'conversacion': porconv}, open(SAL, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # medir contra lo confirmado
    conf = {k: v for k, v in GG.leer().items() if v[1] and v[0] in ('H', 'M')}
    ok = mal = 0; malos = []
    for k, (g, _, _) in conf.items():
        a = porconv.get(k) if ' @ ' in k else out.get(k, {}).get('anim')
        if not a: continue
        h, m = a.get('H', 0), a.get('M', 0)
        if h == m: continue
        d = 'H' if h > m else 'M'
        if d == g: ok += 1
        else: mal += 1; malos.append((k, g, a))
    print('personajes con animación:', len(out), '| contra lo confirmado: acierta', ok, 'falla', mal)
    for x in malos[:20]: print('  FALLA', x)


if __name__ == '__main__':
    main()

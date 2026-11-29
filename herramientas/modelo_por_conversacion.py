# -*- coding: utf-8 -*-
"""(claude1, 27-11-2026) MODELO 3D de cada conversación del Yakuza 5 (pedido del usuario: saber el sexo por el modelo).
Formato (descifrado y comprobado con Kaguya, Riku y Takasugi):
- wdr_en/dispose_string.bin: u16 n en 0; en 0x8, n offsets u32 (big endian) a textos: modelos (c_am_..., c_aw_...),
  animaciones, nombres NPC_...
- wdr_en/pac/pac_STID_<zona>.bin: u16 n en 0; en 0x8, n entradas de 16 bytes: id u32 (= uid de la conversación,
  uidXXXXXXXX.msg), offA u32, offB u32, lenA u16, lenB u16. El bloque B de los NPC (lenB 0x4c/0x98/0xc8) lleva, como u32,
  números de textos de dispose_string: ahí está el MODELO (p. ej. 00340001 -> c_aw_cb02_kaguya).
- Las conversaciones 01xxxxxx (lenB 0x10) no llevan modelo: su guion (bloque A) cita el id de la entrada del NPC
  (0134000c -> 00340001 = Kaguya).
Sexo por el prefijo del modelo: c_am/c_cm/c_em/c_bm... = hombre (m), c_aw/c_cw/c_ew... = mujer (w).
  python -X utf8 modelo_por_conversacion.py  -> trabajo/genero_cine_2711/modelos_conversacion.json
"""
import json, os, re, struct

RAIZ = r'C:\Mods\yakuza5'
WDR = os.path.join(RAIZ, r'trabajo\extraido\wdr_par_en_wdr\wdr_en')
SAL = os.path.join(RAIZ, r'trabajo\genero_cine_2711\modelos_conversacion.json')


def textos():
    e = open(os.path.join(WDR, 'dispose_string.bin'), 'rb').read()
    n = struct.unpack('>H', e[0:2])[0]
    offs = struct.unpack('>%dI' % n, e[8:8 + 4 * n])
    return [e[o:e.index(b'\0', o)].decode('utf-8', 'replace') for o in offs]


ES_MODELO = re.compile(r'^c_[a-z]{1,2}[mwk]?_', re.I)


def sexo(modelo):
    """'H', 'M' o '?' por el prefijo: c_am_, c_cm_, c_em_ (m = hombre); c_aw_, c_cw_, c_ew_ (w = mujer)."""
    m = re.match(r'^c_([a-z])([mw])_', modelo, re.I)
    return {'m': 'H', 'w': 'M'}[m.group(2).lower()] if m else '?'


def main():
    S = textos()
    out = {}
    for f in sorted(os.listdir(os.path.join(WDR, 'pac'))):
        d = open(os.path.join(WDR, 'pac', f), 'rb').read()
        n = struct.unpack('>H', d[0:2])[0]
        E = [struct.unpack('>IIIHH', d[8 + 16 * i:24 + 16 * i]) for i in range(n)]
        zona = f[len('pac_STID_'):-4]
        mod = {}
        for eid, a, b, la, lb in E:
            B = d[b:b + lb]
            vals = struct.unpack('>%dI' % (len(B) // 4), B[:len(B) // 4 * 4])
            # el modelo va junto a un comportamiento («Idle», «Stalk») o una animación (texto que no es modelo); un número
            # suelto entre posiciones (p. ej. 0x400 dentro de las coordenadas) NO cuenta (27-11: daba modelos falsos)
            txt = lambda v: 0 < v < len(S) and not ES_MODELO.match(S[v])
            ms = [S[v] for j, v in enumerate(vals) if 0 < v < len(S) and ES_MODELO.match(S[v]) and 'default' not in S[v]
                  and ((j > 0 and txt(vals[j - 1])) or (j + 1 < len(vals) and txt(vals[j + 1])))]
            if ms: mod[eid] = list(dict.fromkeys(ms))
        ids = {e[0] for e in E}
        for eid, a, b, la, lb in E:
            k = 'uid%08x' % eid
            if eid in mod:
                out.setdefault(k, {'zona': zona, 'modelos': [], 'via': 'propio'})
                out[k]['modelos'] = list(dict.fromkeys(out[k]['modelos'] + mod[eid]))
                continue
            A = d[a:a + la]
            # citas alineadas a 4 bytes y fuera de la cabecera de 16 (27-11: «00 18 00 00» de la cabecera daba una cita falsa)
            refs = [r for r in {struct.unpack('>I', A[i:i + 4])[0] for i in range(16, len(A) - 3, 4)} if r in mod and r != eid]
            if refs:
                ms = list(dict.fromkeys(x for r in sorted(refs) for x in mod[r]))
                o = out.setdefault(k, {'zona': zona, 'modelos': [], 'via': 'cita ' + ', '.join('%08x' % r for r in sorted(refs))})
                o['modelos'] = list(dict.fromkeys(o['modelos'] + ms))
    for v in out.values(): v['sexos'] = sorted({sexo(m) for m in v['modelos']})
    json.dump(out, open(SAL, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    msgs = {f[:-4] for _, _, fs in os.walk(os.path.join(WDR, 'msg')) for f in fs if f.endswith('.msg')}
    con = [k for k in out if k in msgs]
    print(len(out), 'entradas con modelo;', len(con), 'de', len(msgs), 'conversaciones (.msg) con modelo ->', SAL)
    print('un solo sexo:', sum(1 for k in con if len(out[k]['sexos']) == 1))


if __name__ == '__main__':
    main()

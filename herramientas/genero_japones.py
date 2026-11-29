# -*- coding: utf-8 -*-
"""(claude1, 27-11-2026) GÉNERO de quien habla sacado del JAPONÉS ORIGINAL del juego (pedido del usuario: «si no sabes el
sexo por culpa del inglés, ver otros idiomas del mismo juego para confirmar»).
Los .msg japoneses (trabajo/extraido/wdr_ja/wdr_ja/msg) tienen los mismos registros que los ingleses, así que cada línea
inglesa tiene su línea japonesa. Pruebas por personaje:
  - ETIQUETA del nombre en japonés (la misma posición de la tabla de nombres): 女性店員 = dependienta, 男 = hombre...
  - YO: 俺/オレ/僕/ボク/わし/ワシ/おいら (hombre) contra あたし/アタシ/あたい (mujer).
  - FINALES de frase: ぜ/ぞ/だろうが/じゃねえ (hombre) contra かしら/わよ/わね/のよ/なのよ/ですわ (mujer).
    (NO se usan «わ» suelto ni «ですわ/ますわ»: en Osaka los dicen también los hombres; control 27-11: Ueyama.)
OJO (27-11): «どうぞ» (por favor) y «なぜ» (por qué) NO cuentan como «ぞ/ぜ» de hombre; «てよ» quitado (ambos).
OJO: personajes afeminados (Christina) hablan con finales de mujer: los decide el usuario.
Decide solo con 3 pruebas o más y el 85 % hacia un lado. Uso:
  import genero_japones as J; J.pruebas() -> {(archivo, nombre inglés): {'H': n, 'M': n, 'ej': [...]}} y J.por_nombre()
"""
import collections, os, re, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import msg_y5

EN = r'C:\Mods\yakuza5\trabajo\extraido\wdr_par_en_wdr\wdr_en\msg'
JA = r'C:\Mods\yakuza5\trabajo\extraido\wdr_ja\wdr_ja\msg'
ETQ_M = re.compile(r'女|婦|嬢|娘|母|姉|妹|妻|婆|ママ|おばさん|おばちゃん|お姉|少女|ギャル|ホステス|女将|姫|奥さん|おかみ|レディ|マダム')
ETQ_H = re.compile(r'(?<!彼)男|夫|父|兄|弟|爺|じいさん|じいちゃん|おじさん|おじちゃん|少年|坊|ボーイ|親父|オヤジ|紳士|旦那|息子|青年|おっさん|ジジイ')
YO_H = re.compile(r'俺|オレ|おれ(?=は|が|の|に|を|も|も|、|！|\s)|僕|ボク|ぼく(?=は|が|の|に|を|も)|わし(?=は|が|の|に|を|も|ゃ)|ワシ|おいら|オイラ|拙者|俺様')
YO_M = re.compile(r'あたし|アタシ|あたい|アタイ')
FIN_H = re.compile(r'((?<!な)ぜ|(?<!どう)ぞ|だろうが|じゃねえ|じゃねぇ|ねえか|だぜ|てやる)[！!？?。…ー〜]*(?:$|\s|」)')
FIN_M = re.compile(r'(かしら|わよ|わね|のよ|なのよ|だわよ)[！!？?。…ー〜♪]*(?:$|\s|」)')


def nombres(b):
    n = struct.unpack('>H', b[0x0E:0x10])[0]; t = struct.unpack('>I', b[0x10:0x14])[0]; out = []
    for i in range(n):
        q = struct.unpack('>I', b[t + 4 * i:t + 4 * i + 4])[0]; out.append(b[q:b.index(b'\0', q)].decode('utf-8', 'replace'))
    return out


def hablante(r):
    for _, x in r['funcs']:
        if x[0] == 2 and x[1] == 7: return struct.unpack('>H', x[8:10])[0]
    return None


def pruebas():
    out = collections.defaultdict(lambda: {'H': 0, 'M': 0, 'ej': []})
    for dp, _, fs in os.walk(EN):
        for f in fs:
            pe = os.path.join(dp, f); pj = os.path.join(JA, os.path.relpath(pe, EN))
            if not os.path.exists(pj): continue
            be, bj = open(pe, 'rb').read(), open(pj, 'rb').read()
            ne, nj = nombres(be), nombres(bj)
            _, re_ = msg_y5.leer(be); _, rj = msg_y5.leer(bj)
            if len(re_) != len(rj): continue
            mismo = len(ne) == len(nj)
            rel = os.path.relpath(pe, EN).replace('\\', '/')
            for r, j in zip(re_, rj):
                i = hablante(r)
                if i is None or i == 0xFFFF or i >= len(ne): continue
                k = (rel, ne[i]); d = out[k]
                if mismo and i < len(nj) and 'etq' not in d:
                    d['etq'] = nj[i]
                    if ETQ_M.search(nj[i]) and not ETQ_H.search(nj[i]): d['M'] += 2; d['ej'].append(f'nombre en japonés «{nj[i]}» (mujer)')
                    elif ETQ_H.search(nj[i]) and not ETQ_M.search(nj[i]): d['H'] += 2; d['ej'].append(f'nombre en japonés «{nj[i]}» (hombre)')
                t = j['texto'].decode('utf-8', 'replace')
                for pat, g, que in ((YO_H, 'H', 'se llama a sí mismo'), (YO_M, 'M', 'se llama a sí misma'),
                                    (FIN_H, 'H', 'final de hombre'), (FIN_M, 'M', 'final de mujer')):
                    m = pat.search(t)
                    if m:
                        d[g] += 1
                        if len(d['ej']) < 4: d['ej'].append(f'«{m.group(0).strip()}» ({que}) en: {t[:60]}')
    return out


def decidir(h, m, minimo=3, parte=0.85):   # (3: con 2, Riku salía hombre por «頑張るぞ» y una cita con «俺»)
    t = h + m
    if t >= minimo and h / t >= parte: return 'H'
    if t >= minimo and m / t >= parte: return 'M'
    return '?'


def por_nombre(p=None):
    """Suma de todas las conversaciones por nombre inglés -> {nombre: {'H','M','ej','dec'}}."""
    p = p or pruebas(); out = collections.defaultdict(lambda: {'H': 0, 'M': 0, 'ej': []})
    for (_, n), d in p.items():
        o = out[n]; o['H'] += d['H']; o['M'] += d['M']
        for e in d['ej']:
            if len(o['ej']) < 4 and e not in o['ej']: o['ej'].append(e)
    for o in out.values(): o['dec'] = decidir(o['H'], o['M'])
    return out

# -*- coding: utf-8 -*-
"""(claude1, 27-11-2026) GÉNERO en los DIÁLOGOS (.msg de wdr.par) del Yakuza 5, con QUIÉN HABLA de verdad.
Descubierto el 27-11: cada línea lleva la función (tipo 2, sub 7) y en sus bytes 8-9 (u16 big endian) el número del NOMBRE de
quien habla en la tabla de nombres del .msg (u16 n en 0x0E, tabla de u32 en 0x10); 0xFFFF = sin nombre. Ej.: uid0002058b.msg
«Welcome. Will you be coming in, sir?» -> 0 «Attendant»; «No, I'm good for now.» -> 4 «Kiryu».
Para cada línea en español con una palabra con género que habla de quien habla (yo) o de quien escucha (tú) compara con el
género de esa persona. Quien escucha = el otro, si en la conversación solo hablan dos con nombre.
El género SOLO sale de: protagonistas, la tabla comprobada con foto (NOTAS_AGENTES/COMUN/TRADUCCIONES/
YAKUZA_PERSONAJES_Y_GENERO.md) y palabras de oficio en inglés/japonés (Woman/女, Man/男...). Lo demás queda «?» (no se inventa).
  python genero_dialogos.py <msg ingleses (carpeta wdr_en/msg)> <msg en español (carpeta wdr_en/msg del mod)> <salida.json>
"""
import json, os, re, struct, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import msg_y5
from genero_cinematicas import candidatas, legible

# --- género de quien habla (FUENTES: ver arriba; nada de memoria) ---
FIJOS = {
    # protagonistas y personajes comprobados con foto (YAKUZA_PERSONAJES_Y_GENERO.md, 05-11-2026)
    'H': '''Kiryu Saejima Akiyama Shinada Horie Christina Daigo Majima Madarame Aoyama Morinaga Aizawa Watase Yahata Date Himura
Oshima Baba Kugihara Kosaka Okudera Kitakata Nakajima Ogita Nakai Katsuya Kanai Takasugi Uno Ushijima Fujita Sawada Manabe
Sakai Kuwabara Moroboshi Ideno Nishida Masao Ueyama Kurashina Seto Mikasa Minamida Leo-kun Kubota Nishina Kurosawa'''.split(),
    'M': '''Haruka Mayumi Park Yamaura Mai Azusa Hana Milky Hinata Honoka Kaguya Riku Shion Yui Asuka Nanako Airi Yoko Akari
Strawberry Yukina Ayumi Ririka Yuiko Sawamura'''.split(),
}
# Comprobados con el TEXTO DEL JUEGO (frase citada), van antes que todo lo demás. 27-11-2026.
TEXTO = {
    'Wada': ('H', '«Take Wada-san to his house»; la nota vieja «Wada-chan (taxista) mujer» estaba MAL'),
    'Wada-chan': ('H', "el mismo Wada: «He'll give you some advice on the way»"),
    'Wada-san': ('H', '«Take Wada-san to his house»'),
    'Daddy Papa': ('M', 'Matsuno: «¿Olvidaste que nuestra invitada es una mujer?»'),
    'Hirakawa': ('M', "retrato del móvil (keitai_hirakawa) y «Hirakawa-san might have some jobs for me. I'll go ask her.»"),
    'Ishimori': ('M', '«Her name is Ai Ishimori-chan.»'),
    'Takachiho': ('M', "«Please, that any way to treat a lady? ... I'm Chiaki Takachiho» (Gemini dijo hombre por el nombre: MAL)"),
    'Handsome Woman': ('M', 'es Chiaki Takachiho (男装の麗人, mujer vestida de hombre)'),
    'Shirosaka': ('H', '«Saejima taught him that his artless technique was easy to read» (perfil del Coliseo; lo encontró Grok)'),
    'Hozoin': ('H', '«His superior spear skills and fluid movements...» (perfil; lo encontró Grok)'),
    'Hannya': ('H', "«...I'd go back to being the feeble man I once was!» (lo encontró Grok)"),
    'Judy': ('M', "«A fabulous performance by Judy! Once again, she's proven herself to be the queen of jazz!» (lo encontró Grok)"),
    'Mi-chan': ('M', '«Mi-chan, huh? With a cutie like her around...» (lo encontró Grok)'),
    'Mack': ('H', '«Mack Shinozuka... I met him in Kamurocho before.» (lo encontró Grok)'),
    'Yamashita': ('M', "Saejima: «It's on you, little lady» (お嬢ちゃん) y «What kinda girl goes that far for a meal? ... Mami Yamashita» (lo encontró Grok)"),
    'Gonsuke': ('H', '«You saved Gonsuke on the mountain, right? He wanted you to have this.» (lo dijo Gemini)'),
    'Saida': ('H', "«I can't just ignore Saida-san's plea. He's probably still out...» (lo dijo Gemini)"),
    'Himoji': ('H', "«I'm glad Himoji recovered... he seems happy enough.» (lo dijo Gemini)"),
    'Hiromi': ('M', "«(This girl's Hiromi...)» (lo dijo Gemini)"),
    'Shino': ('H', "«you're turnin' things up with Shino-senpai. You're textin' him all day long.»"),
    'Tomoka': ('M', 'WEB: yimbocarimbo.net/RGG/Games/RGG5/AnotherDrama/AnotherDramaDanceBattleStory.htm «Once Haruka has beaten Akari she can now challenge other girls around Soutenbori to Dance Battles» y Tomoka (トモカ) está en esa lista de rivales (lo trajo Grok)'),
    'Emily': ('M', 'WEB: yimbocarimbo.net/RGG/Games/RGG5/AnotherDrama/AnotherDramaDanceBattleStory.htm «Once Haruka has beaten Akari she can now challenge other girls around Soutenbori to Dance Battles» y Emily (エミリ) está en esa lista de rivales (lo trajo Grok)'),
    'Momoko': ('M', 'WEB: yimbocarimbo.net/RGG/Games/RGG5/AnotherDrama/AnotherDramaDanceBattleStory.htm «Once Haruka has beaten Akari she can now challenge other girls around Soutenbori to Dance Battles» y Momoko (モモコ) está en esa lista de rivales (lo trajo Grok)'),
    'Nanase': ('M', 'WEB: yimbocarimbo.net/RGG/Games/RGG5/AnotherDrama/AnotherDramaDanceBattleStory.htm «Once Haruka has beaten Akari she can now challenge other girls around Soutenbori to Dance Battles» y Nanase (ナナセ) está en esa lista de rivales (lo trajo Grok)'),
    'Rino': ('M', 'WEB: yimbocarimbo.net/RGG/Games/RGG5/AnotherDrama/AnotherDramaDanceBattleStory.htm «Once Haruka has beaten Akari she can now challenge other girls around Soutenbori to Dance Battles» y Rino (リノ) está en esa lista de rivales (lo trajo Grok)'),
    'Sara': ('M', 'subhistoria de las extranjeras rescatadas (Shinada): Shinada le dice «All I did was stumble into a lady who I thought could use a... vitamin drink»'),
    'Yasuo': ('H', "WEB (You.com): yakuza.fandom.com/wiki/Okonomiyaki_Performer «An Okonomiyaki Vendor, named Yasuo... Yasuo defends himself»"),
    'Saegusa': ('H', "en la escena habla como «Man»: «I'm Saegusa, the headmaster of this school.» (The Announcer School, Haruka)"),
    'Fujimoto': ('M', 'en la escena habla como «Woman»: «My name is Fujimoto.» (The Announcer School; Gemini dijo hombre por el nombre: MAL)'),
    'Rumi': ('M', "se presenta como «Girl Who Looks Like Fujita»: «I'm Rumi»; usa あたし; «old enough to have a son»"),
    'Yuka': ('M', "«It's Yuka-chan and Rumi-chan!» (las dos chicas del local) y «Yuka-chan... her boyfriend»"),
    'Madoka': ('M', "«(Okay, this girl's named Madoka. I better not forget.)»"),
    'Mizuguchi': ('H', '«The interviewer will be Mizuguchi-san. He can be a little inappropriate at times»'),
    'Fuyumoto': ('H', "WEB (Perplexity): GameFAQs Haruka substories «a TV producer named Fuyumoto. He'll try to rope you into the SBR99 event»"),
    'Kazumi': ('M', "PROBABLE: «You're Kazumi-chan, right?», «sweet cheeks», va con chicas de instituto (ウリ); ninguna frase dice she — mira antes de confirmar"),
    'Emi': ('M', 'PROBABLE: usa ウチ (yo, habla de Osaka de chica), va con Kazumi; ninguna frase dice she — mira antes de confirmar'),
    'Yuta': ('H', 'PROBABLE: niño secuestrado («Let Yuta go!», «Mom! Help!»); ユウ太 es nombre de niño, pero ninguna frase dice boy — mira antes de confirmar'),
    'Jiro Amon': ('H', 'WEB: yakuza.fandom.com/wiki/Jiro_Amon «Second oldest of the Amon brothers», «covers his forehead»'),
    'Kazuya Amon': ('H', "WEB: yakuza.fandom.com/wiki/Amon_Clan «Kazuya first fought Kiryu... he'll pull out a pair of battle axes» (hermano mayor)"),
    'Sango Amon': ('H', 'WEB: yakuza.fandom.com/wiki/Sango_Amon «Sango is a cold-hearted and cruel man»'),
    'Kondo': ('M', '«that cute girl Kondo-san is number two» (subhistoria King of the Mixer)'),
    'Kurata': ('M', "«Ayu Kurata was headed to Theater Square. Maybe she's still there.»"),
    'Yoshimi': ('H', "«They call him Cool Yoshimi! He's cold, he's calculating...»"),
    'Manda': ('H', "«I'd better say hello to Manda-san, the producer... he should be around here somewhere.»"),
    'Koichi': ('H', "es Koichi Takasugi («Hello? It's Mikasa. Oh, Koichi?»), Takasugi confirmado hombre por el usuario"),
    'Ono': ('H', "«You're... the security company guy? Ono-san, was it?» + web: yakuza.fandom.com/wiki/Teppei_Ono («Ono is a man...»)"),
    'Nakayama': ('M', "WEB (You.com): yakuza.fandom.com/wiki/King_of_the_Mixer «The gaunt one introduces herself as Nakayama»; en el juego «I'm Yuki Nakayama!»"),
    'Kanahara': ('H', 'WEB (You.com): yakuza.fandom.com/wiki/A_Special_Place «One of the men introduces himself as Kanahara, representative of Angel Real Estate»'),
    'Toriyama': ('H', "WEB: hermano de Mieko «Milky» Toriyama (yakuza.fandom.com/wiki/Teppei_Ono «Mieko Toriyama's brother»); en el juego «Milky⑬uh, your sister⑬told me you were in trouble»"),
    'Tobe': ('H', 'WEB (You.com): yakuza.fandom.com/wiki/Tobe «Kiryu forgives Tobe and suggests that he try running the bar»'),
    'Hakamada': ('H', "WEB: Takeshi Hakamada de la Alianza Omi, jefe contra Akiyama (vídeo youtube.com/watch?v=lmXqZeSWmDI); en el juego «Omi Alliance. Name's Hakamada.» (sin pronombre)"),
    'Misa': ('M', 'PROBABLE: Misa Yamaura (Yamaura, mujer confirmada por ti): «Misa. You sure found a good one in this girl» — mira la frase antes de confirmar'),
    'Noa Amon': ('M', '«Who is Noa Amon? And what does she mean...» (el japonés dice hombre por su «ぞ»: falla con mujeres duras)'),
    'Christina': ('H', 'tabla con foto: «un famoso instructor de baile» (el japonés dice mujer: habla afeminado)'),
}
MUJER_EN = re.compile(r"\b(woman|women|girl|lady|ladies|mother|mom|mommy|wife|daughter|sister|grandma|granny|old woman|hostess|"
                      r"mama|waitress|madam|miss|queen|female|housewife|schoolgirl|aunt|bride|nun)\b|\b(?:mrs|ms)\.", re.I)
HOMBRE_EN = re.compile(r"\b(man|men|guy|boy|father|dad|daddy|husband|son|brother|grandpa|gramps|old man|gentleman|king|"
                       r"male|waiter|uncle|monk|groom|salaryman|businessman|policeman|fisherman)\b|\bmr\.", re.I)
NO_PERSONA = re.compile(r"^(Talk_|SS1_|HAL_|cab_|adv\d|dummy$|Yes$|No$|\?)")


VOTOS = {}   # nombre -> (he, she, decisión) de genero_por_pronombres.py (se rellena en main)
PROTA = {'Kiryu': 'H', 'Saejima': 'H', 'Akiyama': 'H', 'Shinada': 'H', 'Haruka': 'M'}
LLAMAN = {'Kiryu': r'Kiryu|Uncle Kaz|Suzuki|Kazuma', 'Saejima': r'Saejima|Taiga', 'Akiyama': r'Akiyama|Shun',
          'Shinada': r'Shinada|Tatsuo|Ta-chan', 'Haruka': r'Haruka|Sawamura'}


AFEM = set()   # (27-11) hombres que hablan afeminado (glosario, columna ¿HABLA AFEMINADO? = Sí): de sí mismos en femenino
GLOS = {}    # GLOSARIO_GENERO_Y5.xlsx (glosario_genero.leer): lo que confirma o cambia el USUARIO manda sobre todo lo demás


JAPO = {'archivo': {}, 'nombre': {}}   # pruebas del japonés (genero_japones.py): por (archivo, nombre) y por nombre
GENERICO = re.compile(r"(Staff|Guest|President|Employee|Passenger|Customer|Attendant|Manager|Director|Owner|Voice|Clerk|"
                      r"Dealer|Trader|Student|Youth|Kid|Child|Person|Audience|Crowd|Host|MC|Announcer|Reporter|Fan|Member|"
                      r"Worker|Vendor|Barker|Driver|Officer|Cop|Doctor|Nurse|Teacher|Chef|Cook|Bartender|Guard|Thug|Punk|"
                      r"Yakuza|Client|Shopper|Visitor|Tourist|Local|Resident|Neighbor|Stranger|Assistant|Secretary|Producer|"
                      r"Staffer|Interviewer|Contestant|Judge|Coach|Trainer|Instructor|Caller|Delinquent|Racer|Player|"
                      r"Drunk|Schooler|Politician|Taxi)s?( \d+)?$")   # (27-11) descripciones: puede ser otra persona en cada escena


def genero_nombre(n, archivo=None):
    if archivo:   # fila del glosario para este nombre EN ESTA conversación («Staff @ uid000211d4»), si el usuario la confirmó
        k = f'{n} @ {os.path.basename(archivo)[:-4]}'
        if k in GLOS and GLOS[k][1]: return GLOS[k][0], 'CONFIRMADO por el usuario (esta conversación)'
    g, f = _genero_nombre(n)
    if g != '?': return g, f
    if archivo and (archivo, n) in JAPO['archivo']:
        d = JAPO['archivo'][(archivo, n)]; import genero_japones as J
        gj = J.decidir(d['H'], d['M'])
        if gj != '?': return gj, 'japonés de esta conversación: ' + '; '.join(d['ej'][:2])
        ge = _etiqueta(d.get('etq'))   # (27-11) el NOMBRE japonés ya lo dice («下っ端っぽい男» = hombre) y nada en contra
        if ge and d['M' if ge == 'H' else 'H'] == 0: return ge, f'nombre en japonés «{d["etq"]}» en esta conversación'
    if not GENERICO.search(n) and n in JAPO['nombre'] and JAPO['nombre'][n]['dec'] != '?':
        d = JAPO['nombre'][n]; return d['dec'], 'japonés (todo el juego): ' + '; '.join(d['ej'][:2])
    if not GENERICO.search(n) and n in JAPO['nombre']:   # todas sus etiquetas japonesas dicen lo mismo y ninguna frase en contra
        etqs = {d['etq'] for (a, m), d in JAPO['archivo'].items() if m == n and d.get('etq')}
        gs = {_etiqueta(e) for e in etqs} - {None}
        if len(gs) == 1 and all(_etiqueta(e) for e in etqs):
            ge = gs.pop()
            if JAPO['nombre'][n]['M' if ge == 'H' else 'H'] == 0:
                return ge, 'nombre en japonés: ' + ', '.join(sorted(etqs))
    return '?', ''


def _etiqueta(e):
    if not e: return None
    import genero_japones as J
    m, h = bool(J.ETQ_M.search(e)), bool(J.ETQ_H.search(e))
    return 'M' if m and not h else 'H' if h and not m else None


def _genero_nombre(n):
    if n in GLOS:
        g, conf, fuente = GLOS[n]
        if conf: return g, 'CONFIRMADO por el usuario en el glosario'
    if n in TEXTO: return TEXTO[n][0], 'texto del juego: ' + TEXTO[n][1]
    if n in FIJOS['H']: return 'H', 'tabla con foto'
    if n in FIJOS['M']: return 'M', 'tabla con foto'
    v = VOTOS.get(n)
    if v and v[2] in 'HM': return v[2], 'pronombres del inglés (he %d / she %d)' % (v[0], v[1])
    m, h = MUJER_EN.search(n), HOMBRE_EN.search(n)
    if not m and not h:   # palabra compuesta: «Salesman», «Policewoman» (OJO: «Woman» termina en «man»: va antes MUJER_EN)
        if re.search(r'[a-z]wom[ae]n$', n, re.I): return 'M', 'palabra «%s»' % n
        if re.search(r'[a-z](?<!wo)m[ae]n$', n, re.I): return 'H', 'palabra «%s»' % n
    if m and not h: return 'M', 'palabra «%s»' % m.group(0)
    if h and not m: return 'H', 'palabra «%s»' % h.group(0)
    return '?', ''


def nombres(b):
    n = struct.unpack('>H', b[0x0E:0x10])[0]; t = struct.unpack('>I', b[0x10:0x14])[0]; out = []
    for i in range(n):
        q = struct.unpack('>I', b[t + 4 * i:t + 4 * i + 4])[0]; out.append(b[q:b.index(b'\0', q)].decode('utf-8', 'replace'))
    return out


def hablante(r):
    for _, x in r['funcs']:
        if x[0] == 2 and x[1] == 7: return struct.unpack('>H', x[8:10])[0]
    return None


def main(d_en, d_es, salida):
    items = []; st = collections.Counter()
    try:
        import glosario_genero
        GLOS.update(glosario_genero.leer())
        AFEM.update(glosario_genero.afeminados())
    except ImportError:
        print('AVISO: sin openpyxl no se lee el glosario (ejecutar sin -I)')
    print('glosario:', len(GLOS), 'personajes,', sum(1 for v in GLOS.values() if v[1]), 'confirmados por el usuario')
    pj = os.path.join(os.path.dirname(salida), 'japones.pkl')
    if os.path.exists(pj):
        import pickle
        JAPO['archivo'], JAPO['nombre'] = pickle.load(open(pj, 'rb'))
        print('japonés:', len(JAPO['archivo']), 'personas por conversación')
    pv = os.path.join(os.path.dirname(salida), 'votos_pronombres.json')
    if os.path.exists(pv): VOTOS.update({k: tuple(v) for k, v in json.load(open(pv, encoding='utf-8')).items()})
    for dp, _, fs in os.walk(d_en):
        for f in sorted(fs):
            if not f.endswith('.msg'): continue
            pe = os.path.join(dp, f); ps = os.path.join(d_es, os.path.relpath(pe, d_en))
            be = open(pe, 'rb').read(); bs = open(ps, 'rb').read()
            ne = nombres(be); _, re_ = msg_y5.leer(be); _, rs = msg_y5.leer(bs)
            if len(re_) != len(rs): st['registros_distintos'] += 1; continue
            quien = []
            for r in re_:
                i = hablante(r)
                quien.append(ne[i] if i is not None and i != 0xFFFF and i < len(ne) and not NO_PERSONA.match(ne[i]) else None)
            gente = sorted({q for q in quien if q})
            jugador = None   # «Player»: el protagonista al que nombran los OTROS en esta conversación
            if 'Player' in gente:
                otros_txt = ' '.join(r['texto'].decode('utf-8', 'replace') for r, qq in zip(re_, quien) if qq and qq != 'Player')
                vistos = {p for p, pat in LLAMAN.items() if re.search(r'(?<![A-Za-z])(' + pat + r')(?![A-Za-z])', otros_txt)}
                vistos -= {qq for qq in gente if qq in PROTA}   # (si el protagonista habla con su nombre, no es «Player»)
                gs = {PROTA[p] for p in vistos}
                if len(gs) == 1: jugador = (gs.pop(), 'protagonista: ' + '/'.join(sorted(vistos)))
            for k, (r, s) in enumerate(zip(re_, rs)):
                es = s['texto'].decode('utf-8', 'replace')
                if not es.strip(): continue
                c = candidatas(es)
                if not c: continue
                q = quien[k]; st['candidatas'] += 1
                otros = [g for g in gente if g != q]
                oye = otros[0] if len(otros) == 1 else None
                oye_como = 'único otro' if oye else ''
                if not oye and q:   # (más de dos: quien habló justo antes, o justo después, si es otra persona)
                    for j in list(range(k - 1, max(-1, k - 4), -1)) + list(range(k + 1, min(len(quien), k + 4))):
                        if quien[j] and quien[j] != q: oye, oye_como = quien[j], 'el de al lado (probable)'; break
                arch = os.path.relpath(pe, d_en).replace(os.sep, '/')
                gq, fq = (jugador if q == 'Player' and jugador else genero_nombre(q, arch)) if q else ('?', '')
                go, fo = (jugador if oye == 'Player' and jugador else genero_nombre(oye, arch)) if oye else ('?', '')
                for forma, g in c:
                    tu = forma.startswith('tú:')
                    quien_g, fuente, persona = (go, fo, oye) if tu else (gq, fq, q)
                    if not tu and not forma.startswith('nos:') and q in AFEM:
                        quien_g, fuente = 'M', 'hombre que habla AFEMINADO (glosario): de sí mismo en femenino'
                    import glosario_genero as _GG
                    if _GG.neutra(forma, legible(es)): estado = 'neutra'   # se escribe igual para hombre y mujer
                    elif forma.startswith('nos:'): estado = 'plural'   # (nosotros: grupo, puede ser mixto; no se juzga)
                    else: estado = '?' if quien_g == '?' else ('bien' if quien_g == g else 'CHOCA')
                    st[estado] += 1
                    items.append({'archivo': os.path.relpath(pe, d_en).replace('\\', '/'), 'reg': k, 'habla': q, 'oye': oye,
                                  'gente': gente, 'oye_como': oye_como, 'forma': forma, 'genero_forma': g, 'persona': persona, 'genero_persona': quien_g,
                                  'fuente': fuente, 'estado': estado, 'en': r['texto'].decode('utf-8', 'replace'), 'es': legible(es),
                                  'antes': [legible(x['texto'].decode('utf-8', 'replace')) for x in rs[max(0, k - 3):k]],
                                  'quien_antes': quien[max(0, k - 3):k],
                                  'despues': [legible(x['texto'].decode('utf-8', 'replace')) for x in rs[k + 1:k + 3]],
                                  'quien_despues': quien[k + 1:k + 3]})
    json.dump(items, open(salida, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(dict(st), '->', salida)


if __name__ == '__main__':
    main(*sys.argv[1:4])

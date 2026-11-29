# -*- coding: utf-8 -*-
"""(claude1, 27-11-2026) GLOSARIO DE GÉNERO EDITABLE del Yakuza 5 (pedido del usuario: «dame un glosario editable… así yo
abro y reviso cada PJ y dejamos claro si es hombre o mujer… con la foto del PJ»).
  python glosario_genero.py            -> C:\\Mods\\yakuza5\\GLOSARIO_GENERO_Y5.xlsx (lo crea o lo ACTUALIZA)
Al actualizar CONSERVA lo que el usuario escribió (columnas GÉNERO, ¿CONFIRMADO? y NOTAS). Una fila por personaje que
dice o recibe alguna frase con género en los diálogos, más los que tienen foto del juego.
Columnas: nombre (inglés, como sale en el juego), nombre japonés, GÉNERO (H/M/?, editable), ¿CONFIRMADO? (Sí/No, editable),
propuesta y de dónde sale, foto, veces que habla, frases con género, pruebas del texto inglés (he/she), ejemplo, NOTAS.
Uso en las herramientas: leer() -> {nombre: (género, confirmado, fuente)}.
"""
import collections, io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

RAIZ = r'C:\Mods\yakuza5'
XLSX = os.path.join(RAIZ, 'GLOSARIO_GENERO_Y5.xlsx')   # el del USUARIO: solo lo que falta confirmar
XLSX_CONF = os.path.join(RAIZ, 'GLOSARIO_GENERO_Y5_CONFIRMADOS.xlsx')   # (27-11) lo ya confirmado (por él o automático)


def hojas(data_only=True):
    """Las hojas «Personajes» de los dos glosarios que existan (pendientes y confirmados)."""
    import openpyxl
    return [openpyxl.load_workbook(r, data_only=data_only).active for r in (XLSX, XLSX_CONF) if os.path.exists(r)]
T = os.path.join(RAIZ, 'trabajo', 'genero_cine_2711')
FOTOS = r'C:\Mods\NOTAS_AGENTES\COMUN\TRADUCCIONES\fotos_personajes\yakuza5'
# foto -> nombre como sale en el juego (los archivos los nombró claude2 el 05-11; ver YAKUZA_PERSONAJES_Y_GENERO.md)
FOTO_DE = {'paku': 'Park', 'milk': 'Milky', 'ooshima': 'Oshima', 'kousaka': 'Kosaka', 'anfitriona_sion': 'Shion',
           'anfitriona_hinata': 'Hinata', 'anfitriona_honoka': 'Honoka', 'anfitriona_kaguya': 'Kaguya',
           'anfitriona_riku': 'Riku', 'kiryu_t': None, 'saejima_k': None, 'saejima_l': None, 'baba_k': None,
           'saejima_g': 'Saejima', 'baba_g': 'Baba', 'nazo': '(el hombre misterioso)', 'hanaya': '(el florista de Sai)',
           'coat': '(el detective de Osaka)', '0_HOJA_yakuza5': None}
COLS = ['Nombre interno del juego (inglés)', 'Nombre EN ESPAÑOL en el juego (y japonés)', 'GÉNERO (H / M / ?)', '¿CONFIRMADO POR TI? (Sí / No)',
        'Propuesta: de dónde sale', 'Foto del juego', 'Veces que habla', 'Frases con género (dice / le dicen)',
        'Pruebas del texto inglés (he / she)', 'Ejemplo de lo que dice (inglés || español)', 'NOTAS (tuyas)',
        'Pruebas del japonés (la frase original y qué la delata)', 'PARA DECIDIR: sus frases con lo de antes, en versión HOMBRE y MUJER']
KEITAI = r'C:\Mods\yakuza5\trabajo\extraido\pausepar_pause_en\picture\keitai'   # retratos de la agenda del móvil
KEITAI_DE = {'hirakawa': 'Hirakawa', 'ayako': 'Ayako', 'asuka': 'Asuka', 'master': 'Master'}
SIGNIF = {'俺': '«ore» = yo (hombre)', 'オレ': '«ore» = yo (hombre)', 'おれ': '«ore» = yo (hombre)', '僕': '«boku» = yo (hombre, chico)',
          'ボク': '«boku» = yo (hombre)', 'ぼく': '«boku» = yo (hombre)', 'わし': '«washi» = yo (hombre mayor)', 'ワシ': '«washi» = yo (hombre mayor)',
          'おいら': '«oira» = yo (hombre)', 'あたし': '«atashi» = yo (mujer)', 'アタシ': '«atashi» = yo (mujer)', 'あたい': '«atai» = yo (mujer)',
          'かしら': '«kashira» = me pregunto (final de mujer)', 'わよ': '«wa yo» (final de mujer)', 'わね': '«wa ne» (final de mujer)',
          'なのよ': '«na no yo» (final de mujer)', 'のよ': '«no yo» (final de mujer)', 'てよ': '«te yo» (final de mujer)',
          'だぜ': '«da ze» (final de hombre)', 'ぜ': '«ze» (final de hombre)', 'ぞ': '«zo» (final de hombre)',
          'じゃねえ': '«ja nee» (habla brusca de hombre)', 'ねえか': '«nee ka» (habla brusca de hombre)', 'てやる': '«te yaru» (habla brusca)'}


# (27-11) Formas que la detección marca pero NO cambian con el género (comprobadas una a una en su frase):
# «estoy bajo Kamurocho», «estás justo ahí», «junto a mí», «me quedo contigo», «me pongo manos a la obra», «eres hipócrita»...
NEUTRAS = {'bajo', 'justo', 'junto', 'contigo', 'conmigo', 'adentro', 'afuera', 'tiempo', 'manos', 'mientras', 'tenía',
           'hipócrita', 'aguafiestas', 'casanova', 'cazatalentos', 'exmiembro', 'piloto', 'producto', 'almas', 'fogata', 'claros'}


def neutra(forma, es=''):
    """¿La forma detectada se escribe igual para hombre y mujer? (entonces no hace falta decidir el género por ella)
    Con la frase: «soy solo un cocinero», «ahora soy solo una okama» -> «solo» = «solamente», no cambia."""
    f = forma.split(': ', 1)[-1]; w = f.split()[-1].lower()
    t = ' '.join((es or '').split()); f1 = ' '.join(f.split()); i = t.find(f1)   # (sin saltos de renglón)
    tras = t[i + len(f1):] if es and i >= 0 else ''
    # «¿Te quedas adentro, acurrucado...?»: detrás viene otra palabra con género -> NO es neutra
    if re.match(r',?\s+[a-záéíóúñ]+(ado|ada|ido|ida|ados|adas|idos|idas)\b', tras, re.I): return False
    if w in NEUTRAS: return True
    # «soy solo un cocinero» = «solamente» (no cambia). OJO: «estoy solo en esto» = «sin nadie» SÍ cambia (sola)
    if w == 'solo' and re.match(r'\s+(un|una|unos|unas|otro|otra|otros|otras)\b', tras, re.I): return True
    return False


MOD_COL = 'MODELO 3D del juego (quién está en la escena: m = hombre, w = mujer)'
AFEM_COL = '¿HABLA DISTINTO? escribe «afeminado» (hombre que habla como mujer) o «ruda» (mujer que habla brusco)'
AFEM_COLS = (AFEM_COL, '¿HABLA AFEMINADO? (Sí = sus frases de SÍ MISMO en femenino)')   # (28-11) la vieja también vale


def forma_habla(v):
    """'afeminado', 'ruda' o None según lo escrito en la columna (la vieja usaba «Sí» = afeminado)."""
    t = str(v or '').strip().lower()
    if t.startswith(('sí', 'si', 'afemin')): return 'afeminado'
    if t.startswith(('ruda', 'rudo', 'brusc')): return 'ruda'
    return None


_qd = os.path.join(T, 'decisiones_usuario.json')
DECISIONES = json.load(open(_qd, encoding='utf-8')) if os.path.exists(_qd) else {}   # {fila: {'g': 'H'|'M', 'por_que': ...}}
_qc = os.path.join(T, 'decisiones_claude.json')   # (28-11) lo que claude1 decidió MIRANDO LA FOTO (automático, no del usuario)
DEC_CLAUDE = json.load(open(_qc, encoding='utf-8')) if os.path.exists(_qc) else {}


def AFEM_USUARIO():
    """(28-11) Lo que el usuario decidió en la conversación (trabajo/genero_cine_2711/afeminados_usuario.json)."""
    q = os.path.join(T, 'afeminados_usuario.json')
    return {k: v for k, v in json.load(open(q, encoding='utf-8')).items()} if os.path.exists(q) else {}


def afeminados(ruta=None):
    """Nombres con «Sí» en la columna AFEM_COL: hombre que habla afeminado (en japonés あたし, わよ...): lo que dice de sí
    mismo va en femenino («estoy segura»); lo que le dicen los demás sigue la columna GÉNERO."""
    return {k for k, v in formas_habla().items() if v == 'afeminado'}


def formas_habla():
    """{nombre: 'afeminado' | 'ruda'} de los dos glosarios y de lo que el usuario dijo en la conversación (manda esto)."""
    out = {}
    for ws in hojas():
        cab = [c.value for c in ws[1]]
        j = next((cab.index(c) for c in AFEM_COLS if c in cab), None)
        if j is None: continue
        for r in ws.iter_rows(min_row=2, values_only=True):
            if r and r[0] and len(r) > j and forma_habla(r[j]): out[str(r[0])] = forma_habla(r[j])
    out.update({k: forma_habla(v) for k, v in AFEM_USUARIO().items() if forma_habla(v)})
    return out


PROPUESTA_VIEJA = {}


def _girar(palabra):
    """El mismo adjetivo en el otro género: cansado <-> cansada, un <-> una, ningún <-> ninguna."""
    l = palabra.lower()
    fijo = {'un': 'una', 'una': 'un', 'ningún': 'ninguna', 'ninguna': 'ningún', 'ninguno': 'ninguna', 'nosotros': 'nosotras',
            'nosotras': 'nosotros'}
    if l in fijo: r = fijo[l]
    elif l.endswith('os'): r = l[:-2] + 'as'
    elif l.endswith('as'): r = l[:-2] + 'os'
    elif l.endswith('o'): r = l[:-1] + 'a'
    elif l.endswith('a'): r = l[:-1] + 'o'
    else: return palabra
    return r.capitalize() if palabra[:1].isupper() else r


def dos_versiones(es, forma):
    """La frase con la palabra de género girada, o None. «forma» es lo que encontró genero_cinematicas.candidatas."""
    f = forma.split(': ', 1)[-1]
    i = es.find(f)
    if i < 0: return None
    pal = f.split()
    low = [x.lower() for x in pal]
    if 'un' in low or 'una' in low:
        k = max(j for j, x in enumerate(low) if x in ('un', 'una'))
        pal2 = pal[:k] + [_girar(x) for x in pal[k:]]
    else:
        pal2 = pal[:-1] + [_girar(pal[-1])]
    resto = es[i + len(f):]
    if low[-1] in ('un', 'una', 'ningún', 'ninguna', 'ninguno'):   # «ninguna experta»: también la palabra de detrás
        m = re.match(r'(\s+)([a-záéíóúñ]+)', resto)
        if m: resto = m.group(1) + _girar(m.group(2)) + resto[m.end():]
    return es[:i] + ' '.join(pal2) + resto


def fotos():
    out = {}
    for f in sorted(os.listdir(FOTOS)):
        if not f.lower().endswith('.png'): continue
        s = f[:-4]
        n = FOTO_DE.get(s, s.capitalize())
        if n and n not in out: out[n] = os.path.join(FOTOS, f)
    for k, n in KEITAI_DE.items():
        q = os.path.join(KEITAI, f'2d_yk_keitai_{k}.dds')
        if n not in out and os.path.exists(q): out[n] = q
    return out


def _verde(c):
    """¿La celda está pintada de VERDE (de cualquier tono)? El usuario confirma así a veces (27-11)."""
    f = c.fill
    if not f or not f.fill_type or not f.fgColor or f.fgColor.type != 'rgb': return False
    rgb = str(f.fgColor.rgb)[-6:]
    try: r, g, b = int(rgb[0:2], 16), int(rgb[2:4], 16), int(rgb[4:6], 16)
    except ValueError: return False
    return g > r + 30 and g > b + 30


def leer(ruta=None):
    """{clave: (género, confirmado: bool, fuente)} del glosario (lo que escribió el usuario manda).
    Confirmado = «Sí» en la columna D o la celda de GÉNERO pintada de verde. Clave = nombre, o «nombre @ conversación»."""
    import openpyxl
    if ruta and not os.path.exists(ruta): return {}
    out = {}
    for row in (r for ws in ([openpyxl.load_workbook(ruta, data_only=True).active] if ruta else hojas()) for r in ws.iter_rows(min_row=2)):
        r = [c.value for c in row]
        if not r or not r[0]: continue
        g = (str(r[2] or '?')).strip().upper()[:1]
        conf = str(r[3] or '').strip().lower().startswith('s') or _verde(row[2])
        out[str(r[0])] = (g if g in 'HM' else '?', conf, str(r[4] or ''))
    return out


def pruebas(nombres):
    """Hasta 2 frases inglesas por nombre donde detrás del nombre viene he/she (las que usó genero_por_pronombres)."""
    pat = {n: re.compile(r'(?<![A-Za-z])' + re.escape(n) + r'(?![A-Za-z])[^.!?]{0,80}?\b(he|him|his|she|her)\b', re.I)
           for n in nombres if n and len(n) >= 3 and not n.startswith('(')}
    out = collections.defaultdict(list)
    for l in open(os.path.join(RAIZ, 'trabajo', 'textos_en.jsonl'), encoding='utf-8'):
        t = re.sub(r'<[^>]*>', ' ', json.loads(l)['t']).replace('\n', ' ')
        for n, p in pat.items():
            if len(out[n]) < 2 and p.search(t) and t not in out[n]: out[n].append(t[:160])
    return out


def nombres_es():
    """Nombre de cada hablante como sale EN ESPAÑOL en el juego (filas «extra-nom» del textos.csv de la versión en curso)."""
    import csv
    p = os.path.join(RAIZ, 'entrega_en_curso', 'Herramientas para traduccion', 'trabajo', 'textos.csv')
    out = {}
    for r in csv.DictReader(open(p, encoding='utf-8-sig', newline=''), delimiter=';'):
        if r['donde'].startswith('extra-nom') and r['espanol'].strip():
            out.setdefault(r['ingles'].strip(), r['espanol'].strip())
    return out


def claro(k, n, g, fuente, d, ia_contra, mg=None):
    """(27-11, pedido del usuario: «los que tienen muchas menciones de hombre o mujer, ponlos confirmados; déjame los
    ambiguos») Motivo (texto) si el género propuesto es CLARO, o '' si hay que dejárselo al usuario.
    Claro = NADA en contra (ni japonés, ni pronombres ingleses, ni sus IA) y una prueba fuerte: palabra del nombre
    («Woman», «Salesman»), tabla con foto, rótulo japonés («案内所の男»), frase del texto inglés, japonés con 10 o más
    pruebas, o japonés (3+) y pronombres ingleses (2+) a la vez. El japonés solo con pocas pruebas NO basta
    (falló con Christina, hombre que habla como mujer, y Noa Amon, mujer que habla brusco)."""
    import genero_dialogos as G
    # (27-11) MODELO 3D del personaje (genero_por_modelo.py, 91/91 bien contra lo confirmado): prueba fuerte.
    # Si choca con la propuesta, no se confirma nada (caso Yoko: modelo de hombre y el texto la trata de «she»).
    if mg and g in ('H', 'M') and mg != g: return ''
    if mg and g == '?': g = mg
    ULTIMO['g'] = None
    ga, na = sexo_anim(k)
    if ga and g in ('H', 'M') and ga != g: return ''   # la animación va en contra
    if ga and mg and ga != mg: return ''
    if not mg and g == '?' and ga: g = ga
    mu0 = MODELO_3D.get(k, {}).get('unico') if USAR_UNICO else None
    if not mg and g == '?' and mu0 in ('H', 'M'): g = mu0   # (27-11) un solo modelo en la escena: se prueba abajo
    if g not in ('H', 'M') or ia_contra: return ''
    if mg and not any(x in (fuente or '') for x in ('PROBABLE', 'cambiaste')):
        o = 'M' if g == 'H' else 'H'
        if d and d[o]: return ''
        v = G.VOTOS.get(n) if ' @ ' not in k else None
        vg, vo = ((v[0], v[1]) if g == 'H' else (v[1], v[0])) if v else (0, 0)
        if vo and vo * 3 > vg: return ''
        ULTIMO['g'] = g
        return 'MODELO 3D del juego: ' + MODELO_3D.get(k, {}).get('pruebas', [''])[0] + (f' + animación de {na} frase(s)' if ga else '')
    if ga and not any(x in (fuente or '') for x in ('PROBABLE', 'cambiaste')):   # (28-11) ANIMACIÓN de sus frases
        o = 'M' if ga == 'H' else 'H'
        jg3, jo3 = (d[ga], d[o]) if d else (0, 0)
        v = G.VOTOS.get(n) if ' @ ' not in k else None
        vg3, vo3 = ((v[0], v[1]) if ga == 'H' else (v[1], v[0])) if v else (0, 0)
        pal = str(fuente or '').startswith(('palabra', 'nombre en japonés', 'texto del juego', 'tabla con foto'))
        if not jo3 and not (vo3 and vo3 * 3 > vg3) and (na >= 2 or jg3 >= 1 or vg3 >= 1 or pal):
            ULTIMO['g'] = ga
            return f'ANIMACIÓN de sus frases ({na} de {"hombre" if ga == "H" else "mujer"}, ninguna del otro) + nada en contra'
    mu = MODELO_3D.get(k, {}).get('unico') if USAR_UNICO else None   # (27-11, regla del usuario) un SOLO modelo en sus escenas
    if mu in ('H', 'M') and (g == '?' or g == mu) and not any(x in (fuente or '') for x in ('PROBABLE', 'cambiaste')):
        o = 'M' if mu == 'H' else 'H'
        jg2, jo2 = (d[mu], d[o]) if d else (0, 0)
        v = G.VOTOS.get(n) if ' @ ' not in k else None
        vg2, vo2 = ((v[0], v[1]) if mu == 'H' else (v[1], v[0])) if v else (0, 0)
        pal = g == mu and str(fuente or '').startswith(('palabra', 'nombre en japonés', 'texto del juego'))
        if not jo2 and not vo2 and (jg2 >= 1 or vg2 >= 1 or pal):
            ULTIMO['g'] = mu
            return (f'un solo modelo en su escena ({MODELO_3D[k].get("unico_modelo", "")}) y {jg2 + vg2 or 1} mención(es) del mismo sexo, ninguna en contra')
    if not fuente: return ''
    if any(x in fuente for x in ('PROBABLE', 'WEB', 'sin datos', 'GENÉRICO', 'tiene foto', 'cambiaste')): return ''
    o = 'M' if g == 'H' else 'H'
    jg, jo = (d[g], d[o]) if d else (0, 0)
    if jo: return ''
    v = G.VOTOS.get(n) if ' @ ' not in k else None
    vg, vo = ((v[0], v[1]) if g == 'H' else (v[1], v[0])) if v else (0, 0)
    if vo and vo * 3 > vg: return ''
    extra = f' (japonés {jg} a favor / 0 en contra' + (f'; inglés he/she {vg} a favor / {vo} en contra' if v else '') + ')'
    ULTIMO['g'] = g
    if fuente.startswith(('palabra', 'tabla con foto', 'nombre en japonés', 'texto del juego')): return fuente.split('\n')[0][:160] + extra
    if jg >= 10: return 'japonés claro' + extra
    if jg >= 3 and vg >= 2: return 'japonés e inglés de acuerdo' + extra
    if fuente.startswith('pronombres') and vg >= 3 and jg >= 1: return 'inglés y japonés de acuerdo' + extra
    ULTIMO['g'] = None
    return ''


MODELO_3D = {}   # genero_por_modelo.json
# (27-11) «un solo modelo en la escena»: medido contra lo seguro acierta 85/95 (89 %): el único modelo colocado a veces
# es OTRA persona (la señora junto al vendedor de zapatos). NO basta para confirmar ni para marcar choque: solo informa.
USAR_UNICO = False
ANIM = {}   # (28-11) animacion_por_personaje.json: sexo por la ANIMACIÓN de sus frases (F_ = mujer, M_ = hombre; 55/56)
ULTIMO = {'g': None}   # el género que dio claro() la última vez que dijo que sí


def sexo_anim(k):
    a = (ANIM.get('conversacion', {}).get(k) if ' @ ' in k else ANIM.get('nombre', {}).get(k, {}).get('anim')) or {}
    h, m = a.get('H', 0), a.get('M', 0)
    return ('H', h) if h and not m else ('M', m) if m and not h else (None, 0)


def caso_modelo(k):
    """(28-11) Qué hace falta para decidir con el modelo: 'modelo' (el modelo ya lo dice), 'un modelo' (un solo modelo de
    NPC en cada escena: mirar ese modelo), 'mismo sexo' (varios modelos, todos del mismo sexo), 'ESCENA' (varios modelos
    de distinto sexo: hay que ver la escena del juego para saber cuál habla) o 'sin modelo'."""
    m = MODELO_3D.get(k)
    if not m: return 'sin modelo'
    if m.get('genero') in ('H', 'M'): return 'modelo'
    esc = m.get('escena', [])
    if not esc: return 'sin modelo'
    sex = [set(re.findall(r'= (hombre|mujer|\?)', e)) for e in esc]
    nmod = [e.count(' = ') for e in esc]
    if all(x == 1 for x in nmod): return 'un modelo'
    if any(len(x - {'?'}) > 1 for x in sex): return 'ESCENA'
    return 'mismo sexo'


def texto_modelo(k):
    """Texto de la columna F cuando no hay foto: los modelos 3D de sus escenas y qué hace falta mirar."""
    m = MODELO_3D.get(k, {})
    c = caso_modelo(k)
    cab = {'modelo': 'MODELO dice ' + {'H': 'HOMBRE', 'M': 'MUJER'}.get(m.get('genero'), '') + ': ' + '; '.join(m.get('pruebas', [])[:2]),
           'un modelo': 'UN SOLO MODELO en su escena (míralo; ojo: a veces es otra persona)',
           'mismo sexo': 'VARIOS MODELOS, todos del mismo sexo',
           'ESCENA': 'VARIOS MODELOS de distinto sexo: VER LA ESCENA DEL JUEGO para saber cuál habla',
           'sin modelo': 'SIN MODELO en los datos: decide por el texto'}[c]
    lin = []
    for e in m.get('escena', []):
        lin.append(e)
        mo = MOMENTOS.get(e.split(' ')[0])
        if mo and c in ('ESCENA', 'un modelo', 'mismo sexo'):   # (28-11) en qué momento del juego sale, para verla
            lin.append(f'   MOMENTO: {"/".join(mo["protagonista"])} en {mo["lugar"]}; empieza {mo["empieza"][:120]}'
                       + (f' (español: «{mo["empieza_es"][:90]}»)' if mo.get('empieza_es') else ''))
    return cab + ('\n' + '\n'.join(lin) if lin else '')


MOMENTOS = {}   # momentos.json (momento_conversacion.py)
NUMS = {}   # (28-11) carpetas.json: número fijo de carpeta de cada personaje
CAP_CONF = {}   # (28-11) capturas_confirmados.json: fotos que vio el usuario al confirmar
CAPTURAS = {}   # (28-11) capturas.json (capturas_glosario.py): carpeta con las capturas del vídeo de su escena


def texto_capturas(k):
    c = CAPTURAS.get(k)
    if not c: return ''
    if not c.get('n'): return f'CAPTURAS: carpeta {c["carpeta"]} SIN imágenes (no encontré la escena en los vídeos)\n'
    lin = [f'CAPTURAS: carpeta {c["carpeta"]} ({c["n"]} imágenes, en CAPTURAS_GENERO_Y5\\{c["carpeta"]})']
    for i, x in enumerate(c['capturas'], 1):
        m, sg = divmod(x['seg'], 60)
        lin.append(f'   {i}. {"SALE SU NOMBRE, " if x.get("nombre_visto") else ""}{"dice él/ella" if x["propia"] else "en su escena"}: {x["url"]}&t={x["seg"]}s ({m}:{sg:02d})')
        if x.get('texto'): lin.append(f'      frase en pantalla: «{x["texto"][:150]}»')
    return '\n'.join(lin) + '\n'


def afem_propuesta(n, g):
    """Texto para AFEM_COL si es hombre y en japonés habla como mujer (para que el usuario lo mire y ponga «Sí»)."""
    import genero_dialogos as G
    d = G.JAPO['nombre'].get(n)
    if g == 'M' and d and d['H'] >= 3 and not d['M']:   # (28-11) mujer que en japonés habla como hombre (Noa Amon)
        ej = [e for e in d['ej'] if re.match(r'«[^»]*(俺|オレ|おれ|ぞ|ぜ|てやる|じゃねえ|ねえか|てめえ)', e)]
        if ej: return 'PROPUESTA (escribe «ruda» si lo confirmas): mujer que en japonés habla brusco: ' + ' ; '.join(e.split(' en: ')[0] for e in ej[:3])
    if g != 'H' or not d or d['M'] < 2: return ''
    ej = [e for e in d['ej'] if re.match(r'«[^»]*(あたし|アタシ|わよ|わね|かしら|なのよ)', e)]
    if not ej: return ''
    return 'PROPUESTA (escribe «afeminado» si lo confirmas): en japonés habla como mujer: ' + ' ; '.join(e.split(' en: ')[0] for e in ej[:3])


def main():
    import openpyxl
    from openpyxl.drawing.image import Image as XImg
    from openpyxl.styles import Alignment, Font, PatternFill
    from PIL import Image
    import pickle
    import genero_dialogos as G
    pv = os.path.join(T, 'votos_pronombres.json')
    if os.path.exists(pv): G.VOTOS.update({k: tuple(v) for k, v in json.load(open(pv, encoding='utf-8')).items()})
    viejo = leer()
    G.GLOS.update(viejo)
    pm = os.path.join(T, 'genero_por_modelo.json')
    if os.path.exists(pm): MODELO_3D.update(json.load(open(pm, encoding='utf-8')))
    pmo = os.path.join(T, 'momentos.json')
    if os.path.exists(pmo): MOMENTOS.update(json.load(open(pmo, encoding='utf-8')))
    pca = os.path.join(T, 'capturas.json')
    if os.path.exists(pca): CAPTURAS.update(json.load(open(pca, encoding='utf-8')))
    pnu = os.path.join(T, 'carpetas.json')
    if os.path.exists(pnu): NUMS.update(json.load(open(pnu, encoding='utf-8')))
    pcc = os.path.join(T, 'capturas_confirmados.json')
    if os.path.exists(pcc): CAP_CONF.update(json.load(open(pcc, encoding='utf-8')))
    pa = os.path.join(T, 'animacion_por_personaje.json')
    if os.path.exists(pa): ANIM.update(json.load(open(pa, encoding='utf-8')))
    AUTO = '--auto' in sys.argv   # confirmar solos los claros (una vez; luego se conservan con su motivo)
    auto_viejo = {}
    for w0 in hojas():
        for r in w0.iter_rows(min_row=2, values_only=True):
            if r and r[0] and str(r[3] or '').startswith('Sí (auto'): auto_viejo[str(r[0])] = str(r[4] or '')
    if AUTO:   # (27-11) al repetir --auto se revisan las automáticas (las del usuario no se tocan nunca)
        for k0 in auto_viejo:
            if k0 in G.GLOS: G.GLOS[k0] = (G.GLOS[k0][0], False, '')
    PROPUESTA_VIEJA.clear()   # columna N (oculta): lo que propuso la herramienta la vez anterior
    for w0 in hojas(False):
        for r in w0.iter_rows(min_row=2, values_only=True):
            if r and r[0] and len(r) > 13 and r[13]: PROPUESTA_VIEJA[str(r[0])] = str(r[13])
    pj = os.path.join(T, 'japones.pkl')
    if os.path.exists(pj): G.JAPO['archivo'], G.JAPO['nombre'] = pickle.load(open(pj, 'rb'))
    it = json.load(open(os.path.join(T, 'dialogos.json'), encoding='utf-8'))
    es_de = nombres_es()
    nes = lambda n: es_de.get(n, n) if n else '-'
    habla = collections.Counter()
    for l in open(os.path.join(T, 'hablantes_msg.txt'), encoding='utf-8').read().splitlines()[1:]:
        k, n = l.split('\t', 1); habla[n] = int(k)
    LL = {'½': '¡', '`': 'í'}
    leg = lambda t: ''.join(LL.get(c, c) for c in (t or '')).replace('\r\n', ' / ').replace('\n', ' / ')
    conv = lambda x: os.path.basename(x['archivo'])[:-4]
    # ¿en cuántas conversaciones sale cada nombre (como persona de una frase con género)?
    convs = collections.defaultdict(set)
    for x in it:
        q = x['oye'] if x['forma'].startswith('tú:') else x['habla']
        if q and not x['forma'].startswith('nos:'): convs[q].add(conv(x))
    partir = lambda n: n != 'Player' and bool(G.GENERICO.search(n)) and len(convs.get(n, ())) > 1   # genérico en varias: una fila por charla
    clave = lambda n, x: f'{n} @ {conv(x)}' if partir(n) else n
    filas = collections.OrderedDict()
    def F(k):
        return filas.setdefault(k, {'dice': 0, 'oye': 0, 'nos': 0, 'decidir': [], 'vistos': set(), 'ej': '', 'arch': None, 'gente': set()})
    for x in it:
        quien = x['oye'] if x['forma'].startswith('tú:') else x['habla']
        for n in (x['habla'], x['oye']):
            if n: f = F(clave(n, x)); f['gente'] |= set(x['gente']); f['arch'] = f['arch'] or x['archivo']
        if neutra(x['forma'], x['es']): continue   # (27-11) se escribe igual para hombre y mujer: no cuenta
        if x['forma'].startswith('nos:') and x['habla']: F(clave(x['habla'], x))['nos'] += 1   # «nosotros/nosotras» también cambia el texto
        if not quien or x['forma'].startswith('nos:'): continue
        k = clave(quien, x); f = F(k)
        f['dice' if not x['forma'].startswith('tú:') else 'oye'] += 1
        if not f['ej'] and x['habla'] == quien: f['ej'] = leg(x['es'])[:140] + '\n(inglés: ' + leg(x['en'])[:120] + ')'
        otra = dos_versiones(x['es'], x['forma'])
        if not otra or otra == x['es'] or x['en'] in f['vistos'] or len(f['decidir']) >= 4: continue
        f['vistos'].add(x['en'])
        h, m = (x['es'], otra) if x['genero_forma'] == 'H' else (otra, x['es'])
        antes = [f"[{nes(q)}] {leg(a)[:100]}" for q, a in zip(x['quien_antes'][-2:], x['antes'][-2:]) if a.strip()]
        despues = [f"[{nes(q)}] {leg(a)[:100]}" for q, a in zip(x.get('quien_despues', [])[:1], x.get('despues', [])[:1]) if a.strip()]
        papel = f"le dicen a {nes(quien)} (lo dice {nes(x['habla'])})" if x['forma'].startswith('tú:') else f'{nes(quien)} dice'
        f['decidir'].append(('ANTES: ' + '  |  '.join(antes) + '\n' if antes else '') + f'({papel}; conversación {conv(x)})\n'
                            f'  si es HOMBRE: {leg(h)[:170]}\n  si es MUJER:  {leg(m)[:170]}'
                            + ('\nDESPUÉS: ' + despues[0] if despues else '') + f'\n  (inglés: {leg(x["en"])[:150]})')
    ja = json.load(open(os.path.join(T, 'nombres_en_ja.json'), encoding='utf-8'))
    fo = fotos()
    for n in list(fo) + list(viejo):
        if n not in filas and '@' not in n: F(n)
    base = lambda k: k.split(' @ ')[0]
    orden = sorted(filas, key=lambda k: (0 if base(k) in fo else 1, 1 if ' @ ' in k else 0, base(k) if ' @ ' in k else '',
                                        -(filas[k]['dice'] + filas[k]['oye']), k))
    pr = pruebas(sorted({base(k) for k in filas}))
    ia = json.load(open(os.path.join(T, 'ia_opiniones.json'), encoding='utf-8')) if os.path.exists(os.path.join(T, 'ia_opiniones.json')) else {}
    def opina(quien, n):
        v = ia.get(quien, {}).get(n)
        if not v: return ''
        if v.endswith('?'): return v[0] + ' (solo por el nombre, sin prueba)'
        return v
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Personajes'
    wbc = openpyxl.Workbook(); wsc = wbc.active; wsc.title = 'Personajes'   # (27-11) lo confirmado, en el glosario de claude1
    IAS = [k for k in ia if not k.startswith('_')]   # una columna por IA del usuario (gemini, grok, perplexity...)
    CAB = COLS + ['propuesta de la herramienta (no tocar)'] + [q.upper() + ' (tu IA)' for q in IAS] + ['¿Choca con el juego?', AFEM_COL]
    ws.append(CAB); wsc.append(CAB)
    afem_viejo = {}   # lo que puso el usuario en AFEM_COL la vez anterior
    for w0 in hojas(False):
        cab0 = [c.value for c in w0[1]]
        j0 = next((cab0.index(c) for c in AFEM_COLS if c in cab0), None)
        if j0 is not None:
            afem_viejo.update({str(r[0]): r[j0] for r in w0.iter_rows(min_row=2, values_only=True) if r and r[0] and len(r) > j0 and r[j0]})
    afem_viejo.update({k: v for k, v in AFEM_USUARIO().items()})   # lo decidido con el usuario manda
    afem_viejo = {k: (('afeminado' if forma_habla(v) == 'afeminado' else 'ruda') + ' (confirmado)' if forma_habla(v) else v)
                  for k, v in afem_viejo.items()}
    for c in list(ws[1]) + list(wsc[1]): c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='444444'); c.alignment = Alignment(wrap_text=True, vertical='top')
    tmp = os.path.join(T, 'glosario_fotos'); os.makedirs(tmp, exist_ok=True)
    amar = PatternFill('solid', fgColor='FFF2CC'); verde = PatternFill('solid', fgColor='D9EAD3'); gris = PatternFill('solid', fgColor='EDEDED')
    quitadas = []; salen = []
    verde2 = PatternFill('solid', fgColor='EEF7E9')   # verde claro = confirmado automático
    for k in orden:
        f = filas[k]; n = base(k)
        # (27-11, pedido del usuario) fuera las que no cambian ningún texto: sin frases con género ni «nosotros», y sin confirmar
        # (27-11) las AUTOMÁTICAS que se quedaron sin frases (p. ej. «Politician» al partirlo por escena) también se van;
        # las que confirmó el usuario no se quitan nunca
        if n != 'Player' and (not viejo.get(k, (None, False))[1] or k in auto_viejo) and f['dice'] + f['oye'] + f['nos'] == 0:
            quitadas.append(k); continue
        arch = f['arch'].replace('\\', '/') if f['arch'] else None
        if n.startswith('('): g, fuente = 'H', 'tabla con foto (YAKUZA_PERSONAJES_Y_GENERO.md)'
        elif ' @ ' in k or len(convs.get(n, ())) == 1: g, fuente = G.genero_nombre(n, arch)   # una sola charla: su japonés
        else: g, fuente = G.genero_nombre(n)
        if n == 'Player':
            g, fuente = '?', ('NO ES UN PERSONAJE: es «el protagonista que lleves» (Kiryu, Saejima, Akiyama, Shinada o Haruka). '
                              'No lo confirmes: se decide en cada conversación; si puede ser Haruka, la frase va sin género.')
        elif n in fo and g == '?': fuente = 'tiene foto: mírala'
        elif ' @ ' in k and g == '?': fuente = 'GENÉRICO en esta conversación: mira la columna M (con lo de antes y después) y decide'
        jn = es_de.get(n, '')
        if n in ja:
            jj = collections.Counter(ja[n][1]); jp = ', '.join(x for x, _ in jj.most_common(2) if not x.startswith(('Talk_', '?')))
            jn = (jn + ' / ' if jn else '') + jp
        gu, conf, _ = viejo.get(k, (None, False, ''))
        if k in DECISIONES:   # (28-11) lo que el usuario decidió en la conversación (decisiones_usuario.json) manda
            gu, conf = DECISIONES[k]['g'], True; viejo[k] = (gu, True, 'CONFIRMADO por ti')
        # mis decisiones por foto: siempre que el USUARIO no lo haya confirmado él (si ya estaban como automáticas, siguen)
        foto_claude = k in DEC_CLAUDE and k not in DECISIONES and not (conf and k not in auto_viejo)
        if foto_claude: gu, conf = DEC_CLAUDE[k]['g'], True
        cambio = bool(gu) and not conf and k in PROPUESTA_VIEJA and gu != PROPUESTA_VIEJA[k]
        auto = (conf and k in auto_viejo) or foto_claude
        fuente0 = fuente
        if foto_claude: fuente = 'CONFIRMADO AUTOMÁTICO (foto revisada por claude1): ' + DEC_CLAUDE[k]['por_que']
        elif auto: fuente = auto_viejo[k]
        elif conf: fuente = 'CONFIRMADO por ti'
        elif cambio: fuente = 'lo cambiaste tú (sin confirmar)'
        jt = []
        d = (G.JAPO['archivo'].get((arch, n)) if (' @ ' in k and arch) else None) or G.JAPO['nombre'].get(n)
        if d and (d['H'] or d['M']):
            jt.append(f'japonés: {d["H"]} pruebas de hombre / {d["M"]} de mujer')
            for e in d['ej'][:3]:
                m = re.match(r'«(.+?)» \((.+?)\)(?: en: (.*))?$', e, re.S)
                if m:
                    pal = m.group(1).rstrip('！!？?。…ー〜♪ 」')
                    sig = next((v for kk, v in SIGNIF.items() if pal.endswith(kk) or pal.startswith(kk)), m.group(2))
                    jt.append(f'«{m.group(1)}» = {sig}' + ('\n   en: ' + m.group(3).replace('\r\n', ' ').replace('\n', ' ') if m.group(3) else ''))
                else: jt.append(e)
        if AUTO and auto and not foto_claude:   # ¿sigue teniendo prueba clara? si no, vuelve a «sin confirmar» con la propuesta de ahora
            mg0 = MODELO_3D.get(k, {}).get('genero'); mg0 = mg0 if mg0 in ('H', 'M') else None
            if not claro(k, n, g, fuente0, d, any(opina(q, n)[:1] not in ('', '?', g if g != '?' else mg0) for q in IAS), mg0):
                print('  quito el automático de', k, '(ya no hay prueba clara)', flush=True)
                conf = auto = False; gu = None; fuente = fuente0
        if AUTO and not conf and not cambio and n != 'Player':
            mg = MODELO_3D.get(k, {}).get('genero')
            mg = mg if mg in ('H', 'M') else None
            why = claro(k, n, g, fuente, d, any(opina(q, n)[:1] not in ('', '?', g if g != '?' else mg) for q in IAS), mg)
            if why: conf, auto, gu = True, True, (ULTIMO['g'] or (g if g in ('H', 'M') else mg)); fuente = 'CONFIRMADO AUTOMÁTICO (27-11, pruebas claras, nada en contra): ' + why
        con = ', '.join(nes(x) for x in sorted(f['gente']) if x != n and not x.startswith(('How to', 'About'))) if ' @ ' in k else ''
        if n != 'Player':   # (28-11, pedido del usuario) delante del nombre, dónde están sus capturas (también si ya lo confirmó pero choca)
            cc = CAPTURAS.get(k, {}); nn = cc.get('carpeta') or ('%03d' % NUMS[k] if k in NUMS else '---')
            if cc.get('n') and any(x.get('nombre_visto') for x in cc.get('capturas', [])): pre = f'Personaje de la carpeta {nn}'
            elif cc.get('n'): pre = f'EN ESPERA (a falta de nombre) {nn}'
            else: pre = f'EN ESPERA (sin fotos) {nn}'
            jn = pre + ' — ' + (jn or k)
        fila = [k, jn, gu if (conf or cambio) else g, ('Sí (automático)' if auto else 'Sí') if conf else 'No',
                fuente or 'sin datos: decide tú (mira las dos versiones de la columna M)', (texto_capturas(k) + texto_modelo(k)) if (n not in fo or ' @ ' in k) else texto_capturas(k),
                habla.get(n, 0), f"{f['dice']} / {f['oye']}" + (f" + {f['nos']} «nosotros»" if f['nos'] else ''), '\n'.join(pr.get(n, [])) if ' @ ' not in k else ('en esta charla: ' + con),
                f['ej'], '', '\n'.join(jt), '\n\n'.join(f['decidir']), g] + [opina(q, n) for q in IAS] + [
                ('SÍ: el juego dice ' + g) if g in 'HM' and any(opina(q, n)[:1] not in ('', '?', g) for q in IAS) else '',
                afem_viejo.get(k) or afem_propuesta(n, gu if (conf or cambio) else g)]
        # (27-11, regla del usuario) «que nada choque con su confirmación de sexo»: solo pasa al glosario de claude1 si
        # NADA va en contra del sexo confirmado (modelo, único modelo de la escena, japonés, pronombres ingleses, sus IA).
        choques = []
        gfin = fila[2] if fila[2] in ('H', 'M') else None
        if conf and gfin and n != 'Player':
            NOM = {'H': 'HOMBRE', 'M': 'MUJER'}
            m3 = MODELO_3D.get(k, {})
            if m3.get('genero') in ('H', 'M') and m3['genero'] != gfin: choques.append('el MODELO 3D dice ' + NOM[m3['genero']])
            elif USAR_UNICO and m3.get('unico') in ('H', 'M') and m3['unico'] != gfin: choques.append('el único modelo de su escena es de ' + NOM[m3['unico']])
            afem = bool(forma_habla(afem_viejo.get(k)))   # habla afeminado / ruda confirmado: lo del habla no choca
            ga2, na2 = sexo_anim(k)
            if afem: ga2 = None
            if ga2 and ga2 != gfin: choques.append(f'la ANIMACIÓN de sus frases es de {NOM[ga2]} ({na2})')
            if d and d.get('dec') in ('H', 'M') and d['dec'] != gfin and not afem: choques.append(f'el japonés dice {NOM[d["dec"]]} ({d["H"]} H / {d["M"]} M)')
            v = G.VOTOS.get(n) if ' @ ' not in k else None
            if v and v[2] in ('H', 'M') and v[2] != gfin: choques.append(f'los pronombres del inglés dicen {NOM[v[2]]} (he {v[0]} / she {v[1]})')
            for q in IAS:
                o = opina(q, n)
                if o[:1] in ('H', 'M') and o[:1] != gfin and 'sin prueba' not in o: choques.append(f'{q} dice {NOM[o[:1]]}')
        if choques and DECISIONES.get(k, {}).get('choque_explicado'): choques = []   # (28-11) el usuario ya lo explicó
        if choques:
            jr = len(COLS) + 1 + len(IAS)
            fila[jr] = ('CHOCA con lo confirmado: ' + '; '.join(choques) + ('\n' + fila[jr] if fila[jr] else ''))
        salen.append((auto, k, n, fila, conf and not choques))
    # las automáticas al final; (28-11) en el glosario del usuario, primero los que YA tienen capturas (revisa por lotes)
    for auto, k, n, fila, conf in sorted(salen, key=lambda t: (t[0], not CAPTURAS.get(t[1], {}).get('n'))):
        hoja = wsc if (conf or n == 'Player') else ws
        hoja.append(fila); r = hoja.max_row
        for c in hoja[r]: c.alignment = Alignment(wrap_text=True, vertical='top')
        hoja.cell(r, 3).fill = (verde2 if auto else verde) if conf else (gris if n == 'Player' else amar)
        if str(fila[len(COLS) + 1 + len(IAS)] or '').startswith('CHOCA con lo confirmado'):   # confirmado pero algo va en contra
            hoja.cell(r, 3).fill = PatternFill('solid', fgColor='F4CCCC')
        if n in fo and ' @ ' not in k:
            im = Image.open(fo[n]).convert('RGBA'); bg = Image.new('RGBA', im.size, (60, 60, 60, 255)); bg.alpha_composite(im)
            im = bg.convert('RGB'); im.thumbnail((110, 110))
            q = os.path.join(tmp, re.sub(r'\W+', '_', n) + '.png'); im.save(q)
            hoja.add_image(XImg(q), f'F{r}'); hoja.row_dimensions[r].height = 86
        ref = CAP_CONF.get(k, {}).get('foto_referencia')
        if hoja is wsc and ref and os.path.exists(ref):   # (28-11) la foto que vio el usuario al confirmar, de referencia
            im = Image.open(ref).convert('RGB'); im.thumbnail((360, 203))
            q = os.path.join(tmp, 'ref_' + re.sub(r'\W+', '_', k) + '.png'); im.save(q)
            hoja.add_image(XImg(q), f'F{r}'); hoja.row_dimensions[r].height = 160
            hoja.cell(r, 6).value = ('FOTO QUE VISTE AL CONFIRMAR (todas en ' + CAP_CONF[k].get('carpeta_confirmada', '') + ')\n\n\n\n\n\n\n\n\n'
                                     + str(hoja.cell(r, 6).value or ''))
    notas = {str(r[0]): r[10] for w0 in hojas(False) for r in w0.iter_rows(min_row=2, values_only=True) if r and r[0] and len(r) > 10 and r[10]}
    for k0, v0 in list(DECISIONES.items()) + list(DEC_CLAUDE.items()):   # el porqué de lo decidido en la conversación va a sus notas (sin borrar las del usuario)
        if v0.get('por_que') and v0['por_que'] not in str(notas.get(k0) or ''):
            notas[k0] = (str(notas[k0]) + '\n' if notas.get(k0) else '') + v0['por_que']
    for row in list(ws.iter_rows(min_row=2)) + list(wsc.iter_rows(min_row=2)):
        if str(row[0].value) in notas: row[10].value = notas[str(row[0].value)]
    for h in (ws, wsc):
        for i, w in enumerate([26, 26, 12, 14, 34, 45, 9, 12, 45, 55, 30, 50, 110, 8] + [30] * len(IAS) + [22, 30], 1): h.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w
        h.column_dimensions['N'].hidden = True
        h.freeze_panes = 'B2'; h.auto_filter.ref = h.dimensions
    ay = wb.create_sheet('Cómo usarlo')
    for l in ['GLOSARIO DE GÉNERO - YAKUZA 5 (lo crea herramientas\\glosario_genero.py; al rehacerlo se conserva lo tuyo)', '',
              'Columna A: nombre INTERNO del juego (en inglés; con él lo encuentran las herramientas: no lo cambies).',
              'Columna B: cómo sale su nombre EN ESPAÑOL en el juego (y en japonés).',
              '1. Columna C (GÉNERO): H = hombre, M = mujer, ? = no se sabe. Viene con mi propuesta: cámbiala si está mal.',
              '2. Columna D (¿CONFIRMADO POR TI?): pon «Sí» (o pinta de verde la celda C) cuando lo hayas revisado.',
              '   Amarillo = sin confirmar, verde = confirmado, gris = «Player» (no es un personaje).',
              '3. Filas «Nombre @ uid…»: un nombre GENÉRICO (Staff, Employee...) en UNA conversación concreta: cada una es otra persona.',
              '4. Para decidir: foto (F), pruebas del inglés (I), ejemplo (J), japonés (L) y la columna M: sus frases con lo de',
              '   ANTES y DESPUÉS, escritas «si es HOMBRE» y «si es MUJER». Elige la que tenga sentido.',
              '5. Columna K: tus notas. Guarda con el mismo nombre (formato Excel).',
              '   «Sí (automático)» (verde claro, al final) = lo confirmé yo porque las pruebas son claras y nada va en contra;',
              '   el motivo está en la columna E. Si alguno está mal, pon «No» y cámbialo: se respeta al rehacer.',
              '6. Última columna (¿HABLA AFEMINADO?): «Sí» = es hombre pero habla como mujer (en japonés あたし, わよ...):',
              '   lo que dice de sí mismo irá en femenino («no estoy segura»); lo que le dicen los demás sigue la columna C.', '',
              'Las herramientas usan SIEMPRE lo que pongas aquí. Lo que quede «?» o sin confirmar no se da por seguro.']:
        ay.append([l])
    ay.column_dimensions['A'].width = 120
    ay.append(['']); ay.append(['(27-11) Aquí SOLO está lo que falta confirmar. Lo confirmado (tuyo o automático) se mueve a'])
    ay.append(['GLOSARIO_GENERO_Y5_CONFIRMADOS.xlsx al rehacer. Si algo de allí está mal, cámbialo allí y pon «No»: vuelve aquí.'])
    wb.save(XLSX)
    ayc = wbc.create_sheet('Cómo usarlo')
    for l in ['GLOSARIO DE GÉNERO CONFIRMADO - YAKUZA 5 (el de claude1; lo crea herramientas\\glosario_genero.py)', '',
              'Aquí va lo YA confirmado: «Sí» = por el usuario; «Sí (automático)» = por claude1 con pruebas claras (motivo en E).',
              'Las herramientas leen los dos glosarios. Para corregir algo: cambia el género (C) y pon «No» en D: vuelve al del usuario.']:
        ayc.append([l])
    ayc.column_dimensions['A'].width = 120
    wbc.save(XLSX_CONF)
    st = collections.Counter(ws.cell(r, 3).value for r in range(2, ws.max_row + 1))
    conf = sum(1 for r in range(2, wsc.max_row + 1) if wsc.cell(r, 4).value == 'Sí')
    print('CONFIRMADOS ->', XLSX_CONF, ':', wsc.max_row - 1, 'filas (tuyas', conf, '| automáticas',
          sum(1 for r in range(2, wsc.max_row + 1) if str(wsc.cell(r, 4).value).startswith('Sí (auto')), ')')
    print('PARA CONFIRMAR ->', end=' ')
    print(ws.max_row - 1, 'filas', dict(st), '| confirmadas', conf, '| por conversación', sum(1 for k in filas if ' @ ' in k), '| quitadas (no cambian el texto)', len(quitadas), '->', XLSX)


if __name__ == '__main__':
    main()

# -*- coding: utf-8 -*-
"""(claude1, 27-11-2026) GÉNERO en los subtítulos de las CINEMÁTICAS (auth/subtitle.par) del Yakuza 5.
Queja de Steam (27-11): «personajes masculinos se refieren a sí mismos en femenino y viceversa».
Busca las frases donde quien habla se describe a sí mismo con una palabra que lleva género («estoy cansada»,
«soy nuevo», «yo misma», «encantado») y dice de qué escena son, en qué segundo y quién sale en la escena
(los modelos de la escena: c_am_/c_cm_ = hombre, c_aw_/c_cw_ = mujer).
  python genero_cinematicas.py <subtitle.par del mod> <subtitle.par original> <carpeta data\\auth del juego> <salida.json>
"""
import json, os, re, subprocess, sys, tempfile, shutil, collections

PARTOOL = r'C:\Mods\yakuza5\entrega_v110\Herramientas para traduccion\programas\ParTool\ParTool.exe'
FPS = 30000 / 1001   # los tiempos de los subtítulos van en fotogramas (comprobado con el vídeo a1010.usm, 27-11)

# verbos en PRIMERA persona (yo / nosotros) que van con un adjetivo o participio que concuerda con quien habla
# (solo formas que SIEMPRE son «yo» o «nosotros»; «estaba/era/sería» también pueden ser «él/ella/eso»: solo con «yo» delante)
V1 = (r"estoy|soy|estuve|he sido|he estado|me siento|me sentí|me sentía|me veo|parezco|me quedé|me quedo|me he quedado|"
      r"sigo|seré|estaré|me he vuelto|me volví|me puse|me pongo|me encuentro|me considero|me hice|"
      r"yo estaba|yo era|yo fui|yo sería|yo estaría|yo seguía|"
      r"estamos|somos|estuvimos|hemos sido|hemos estado|nos sentimos|nos quedamos|seguimos|seremos|estaremos|"
      r"nosotr[oa]s estábamos|nosotr[oa]s éramos")
ADV = r"(?:(?:muy|tan|bastante|demasiado|un poco|algo|todo|toda|realmente|más|menos|ya|aún|todavía|tan solo|casi|no|nada)\s+)*"
ADJ = re.compile(r"\b(?:" + V1 + r")\s+" + ADV + r"([a-záéíóúñ]+?(?:o|a|os|as))\b", re.I)
# SEGUNDA persona (a quién se le habla): en C3010 Kiryu le dice a Mirei Park «¿Qué te hace estar tan seguro?» (27-11)
V2 = (r"estás|eres|estuviste|has sido|has estado|te sientes|te sentiste|te ves|pareces|te quedaste|te quedas|sigues|serás|"
      r"estarás|te has vuelto|te volviste|te pusiste|te hace estar|te hace sentir|tú estabas|tú eras|"
      r"está usted|es usted|se ve usted|estén|estés|seas|que sea usted")   # («se siente» quitado: casi siempre impersonal)
ADJ2 = re.compile(r"\b(?:" + V2 + r")\s+" + ADV + r"([a-záéíóúñ]+?(?:o|a|os|as))\b", re.I)
SOLAS = re.compile(r"(?:^|[¡¿\"\s,])(encantad[oa]|agradecid[oa]|obligad[oa]|yo mism[oa]|nosotr[oa]s mism[oa]s|"
                   r"nosotras|para ser (?:sincer|honest|franc)[oa]|(?:hij|niñ)[oa] únic[oa]|"
                   r"(?:soy|no soy|yo era|yo fui|me volví|me convertí en) (?:un|una)(?= )(?! vez)(?: \w+)?)\b", re.I)
# («nosotros» suelto vale para grupos mixtos: solo se mira «nosotras»; fallos reales de antes: «soy una mala mentirosa»,
#  «para ser sincera» (Akiyama), «¿eres hija única?» a Kiryu)
NO = set('''nada algo poco mucho otra otro una uno esa eso esta esto toda todo ahora hora casa ropa cosa forma manera nunca
siempre ya para pero como cuando donde aquí mismo misma ama amo yakuza cara hacia contra arriba abajo dentro fuera fuerza
idea persona gente tuyo tuya mío mía suyo suya cuanto cuanta tanto tanta cierto cierta verdad problema culpa trabajando
buscando esperando hablando pensando haciendo diciendo yendo tratando intentando mirando idiota egoísta optimista
pesimista policía guía artista mejor peor capaz feliz tarde temprano bueno buena malo mala solo sola nuevo nueva aquí allí
este esta ese esa mi tu su la lo las los al del en de con por sin un muy tan más sobre entre hasta desde hacia también
camino ruina deuda yakuza taxista idol cantante pareja familia boca broma prisa marcha cerca lejos basura nadie basta
mentira tontería hermanos hermanas amigos amigas socios gemelos'''.split())
NO -= {'solo', 'sola', 'nuevo', 'nueva'}   # «estoy sola», «soy nueva» sí hablan de quien habla
# («bueno/malo» se quedan fuera: «está bueno» casi nunca describe a la persona)
NO |= {'todavía', 'tras', 'aún', 'demasiado', 'demasiada', 'siquiera', 'incluso'}   # (adverbio: «soy un poco demasiado joven»)
# sustantivos que NO cambian con quien habla («soy una carga», «soy miembro», «soy periodista»): 27-11, falsos positivos reales
FIJO_SUST = set('''persona personas medio muchísimo oveja ovejas gárgaras carga víctima agencia desastre cebo miembro okama estrella superestrella clase gallina
basura vergüenza molestia leyenda figura celebridad idol poco tanto montón par rato vez buen mal ex caridad
cosa personaje tipo mascota manjar apenas'''.split())   # (Y6 27-11: «soy tipo A», «una mascota», «un manjar», «soy apenas un...»)
LETRAS = {'`': 'í', '~': 'í', '|': 'Í'}   # letras cambiadas de la fuente del juego (ver herramienta_traduccion.py LETRAS)


def partool(*a):
    r = subprocess.run([PARTOOL, *a], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if r.returncode: raise RuntimeError(r.stdout[-300:])


def filas(p):
    t = open(p, 'rb').read().decode('utf-16')
    out = []
    for m in re.finditer(r'(?:^|\r\n)(\d+)\t(\d+)\t("(?:[^"]|"")*"|[^\t]*)', t, re.S):
        s = m.group(3)
        if s.startswith('"'): s = s[1:-1].replace('""', '"')
        out.append((int(m.group(1)), int(m.group(2)), s))
    return out


def legible(s):
    for a, b in LETRAS.items(): s = s.replace(a, b)
    return s


def genero_palabra(w):
    w = w.lower()
    if w.startswith('nosotr'): return 'M' if w.endswith('as') else 'H'
    base = w[:-1] if w.endswith('s') else w
    return 'H' if base.endswith('o') else 'M' if base.endswith('a') else '?'


def _sin_tildes(w):
    return w.translate(str.maketrans('áéíóú', 'aeiou'))


def _sin_genero(w):
    """Palabras que no dicen nada del género de la persona: gerundios (también con pronombre: «pensándolo»),
    -ista/-istas (periodista, taxista), las de la lista NO y las de FIJO_SUST."""
    l = w.lower(); n = _sin_tildes(l)
    return (l in NO or l in FIJO_SUST or len(w) < 4 or re.search(r'(ando|iendo|endo|yendo)(lo|la|los|las|le|les|me|te|se|nos)?$', n)
            or re.search(r'istas?$', n))


PLURAL = re.compile(r'^(estamos|somos|estuvimos|hemos|nos |seguimos|seremos|estaremos|nosotr)', re.I)


# A QUIÉN SE LE HABLA por cómo lo llaman (27-11: Hana le decía «Jefa» y «arréglalo tú misma» a Akiyama)
VOC = re.compile(r"(?:^|[¡¿\"\s,.!?…]|½)(jef[ae]|señora?|señorita|amig[oa]|chic[oa]|muchach[oa]|abuel[oa]|ti[oa]|"
                 r"herman[oa]|querid[oa]|compañer[oa]|novat[oa]|maestr[oa]|president[ea]|hij[oa]|niñ[oa]|"   # («cariño» vale para los dos)
                 r"jovencit[oa]|guap[oa]|viej[oa]|preciosa?|preciosos?)(?=\s*[,.!?…;]|\s*$)", re.I)
VOC_ANTES = re.compile(r"(?:^|[¡¿\"\s]|½)$")
TU_MISMO = re.compile(r"\b(tú mism[oa]|usted mism[oa]|ti mism[oa]|contigo mism[oa])\b", re.I)


def vocativos(e):
    """[(forma, género)] de los nombres con los que se llama a quien escucha («Jefa, ¿puedes...?», «...gracias, amigo.»)."""
    out = []
    for m in VOC.finditer(e):
        w = m.group(1); l = w.lower()
        antes = e[:m.start(1)].rstrip()
        if antes and not re.search(r'[,¡¿!?.…"]$|½$', antes): continue   # vocativo = al principio o tras coma/signo
        if l in ('tia', 'tio') or (l in ('señor',) and False): continue
        g = 'M' if l in ('señora', 'señorita', 'jefa', 'presidenta', 'preciosa') or (l.endswith('a') and l not in ('señora',) and not l.endswith('ente')) else 'H'
        if l in ('señor', 'jefe', 'presidente'): g = 'H'
        out.append(('tú: llamado «' + w + '»', g))
    for m in TU_MISMO.finditer(e):
        out.append(('tú: ' + m.group(1), 'M' if m.group(1).lower().endswith('a') else 'H'))
    return out


HABER = re.compile(r'\b(he|has|ha|hemos|han|había|habías|habían|habíamos|haya|hayan|habría|habrían)\s+$', re.I)


def candidatas(es):
    """[(forma, género)]: «tú: ...» = habla de quien ESCUCHA; «nos: ...» = plural (nosotros: vale para grupos mixtos)."""
    e = legible(es)
    res = []
    for m in ADJ.finditer(e):
        w = m.group(1)
        if _sin_genero(w) or w[0].isupper() and m.start(1) > 0: continue   # (nombres: «Soy Aoyama»)
        if w.lower() in ('ninguno', 'ninguna'):   # «no soy ninguna experta» sí; «no soy ninguna clase de...» no
            sig = re.match(r'\s+([a-záéíóúñ]+)', e[m.end():])
            if not sig or _sin_genero(sig.group(1)) or sig.group(1).lower() in FIJO_SUST: continue
        f = m.group(0).strip()
        res.append((('nos: ' + f) if PLURAL.match(f) else f, genero_palabra(w)))
    for m in ADJ2.finditer(e):   # (se marca con «tú:» delante: el género es el de quien ESCUCHA)
        w = m.group(1)
        if _sin_genero(w) or w[0].isupper() and m.start(1) > 0: continue
        res.append(('tú: ' + m.group(0).strip(), genero_palabra(w)))
    for m in SOLAS.finditer(e):
        w = m.group(1); p = w.lower().split()
        if HABER.search(e[:m.start(1)]): continue   # «me han encantado», «me habían agradecido»: verbo, no adjetivo
        if ('un' in p or 'una' in p) and (len(p) < 3 or _sin_genero(p[-1]) and p[-1] not in ('estudiante',)): continue
        if 'un' in p or 'una' in p: g = 'M' if 'una' in p else 'H'
        elif p[0] == 'para': g = genero_palabra(p[-1])
        elif p[0][:3] in ('hij', 'niñ'): g = genero_palabra(p[0])
        else: g = genero_palabra(p[-1])
        res.append((w, g))
    res += vocativos(e)
    return res


def reparto(auth_dir, escena, tmp):
    """Modelos que salen en la escena (res.bin de cada plano) -> {'H': {...}, 'M': {...}, '?': {...}}"""
    p = os.path.join(auth_dir, escena.lower() + '.par')
    if not os.path.exists(p): return None
    d = os.path.join(tmp, escena); partool('extract', p, d)
    for _ in range(3):
        for dp, _, fs in os.walk(d):
            for f in fs:
                if f.endswith('.par'):
                    q = os.path.join(dp, f)
                    try: partool('extract', q, q[:-4] + '_x'); os.remove(q)
                    except RuntimeError: pass
    gente = collections.defaultdict(set)
    for dp, _, fs in os.walk(d):
        for f in fs:
            if f == 'res.bin':
                for m in re.finditer(rb'c_([a-z]{2})_([A-Za-z0-9_]+)', open(os.path.join(dp, f), 'rb').read()):
                    t, n = m.group(1).decode(), m.group(2).decode()
                    g = 'H' if t in ('am', 'cm') else 'M' if t in ('aw', 'cw') else '?'
                    gente[g].add(f'c_{t}_{n}')
    shutil.rmtree(d, ignore_errors=True)
    return {k: sorted(v) for k, v in gente.items()}


def main(mod_par, orig_par, auth_dir, salida):
    tmp = tempfile.mkdtemp(prefix='gen_cine_')
    try:
        partool('extract', mod_par, os.path.join(tmp, 'mod')); partool('extract', orig_par, os.path.join(tmp, 'orig'))
        items = []
        for f in sorted(os.listdir(os.path.join(tmp, 'mod'))):
            m, o = filas(os.path.join(tmp, 'mod', f)), filas(os.path.join(tmp, 'orig', f))
            for i, ((a, b, es), (_, _, en)) in enumerate(zip(m, o)):
                c = candidatas(es)
                if not c: continue
                items.append({'escena': f[:-4], 'fila': i, 'desde': a, 'hasta': b, 'seg': round(a / FPS, 2),
                              'en': en, 'es': legible(es), 'formas': c,
                              'antes': [legible(x[2]) for x in m[max(0, i - 2):i]],
                              'despues': [legible(x[2]) for x in m[i + 1:i + 3]],
                              'antes_en': [x[2] for x in o[max(0, i - 2):i]], 'despues_en': [x[2] for x in o[i + 1:i + 3]]})
        cache = {}
        for it in items:
            e = it['escena']
            if e not in cache: cache[e] = reparto(auth_dir, e, tmp)
            it['reparto'] = cache[e]
        json.dump(items, open(salida, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(len(items), 'frases candidatas en', len(cache), 'escenas ->', salida)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main(*sys.argv[1:5])

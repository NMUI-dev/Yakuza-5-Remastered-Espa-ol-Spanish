# -*- coding: utf-8 -*-
r"""(claude1, 28-11-2026) Pedido del usuario: por cada personaje sin confirmar del glosario, una CARPETA numerada con hasta 5
capturas del momento de su diálogo (sacadas de vídeos de YouTube), y en el glosario «Personaje de la carpeta NNN».
Las capturas solo se guardan si en pantalla sale una frase de SU conversación (OCR + parecido >= 80): seguro de esa escena.
Prefiere las frases que dice él/ella (en pantalla sale su nombre y casi siempre su cara).
  python -X utf8 capturas_glosario.py  -> C:\Mods\yakuza5\CAPTURAS_GENERO_Y5\NNN\ + trabajo/genero_cine_2711/capturas.json
"""
import collections, glob, json, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glosario_genero as GG, genero_dialogos as G, msg_y5
from capturas_video import buscar_en_video, TMP, Aparcado

T = GG.T
DEST = r'C:\Mods\yakuza5\CAPTURAS_GENERO_Y5'
MSG = r'C:\Mods\yakuza5\trabajo\extraido\wdr_par_en_wdr\wdr_en\msg'
SAL = os.path.join(T, 'capturas.json')
NUM = os.path.join(T, 'carpetas.json')   # número fijo de carpeta por personaje
MAX_DURA = 4 * 3600


_GENERICAS = None


def genericas():
    """(28-11) Frases que salen en 3 o más conversaciones: mensajes del sistema («You got 1,800 experience points.»),
    saludos repetidos... No sirven para saber de qué escena es la captura."""
    global _GENERICAS
    if _GENERICAS is None:
        cuenta = collections.Counter()
        for p in glob.glob(os.path.join(MSG, '*', '*.msg')):
            _, regs = msg_y5.leer(open(p, 'rb').read())
            for t in {r['texto'].decode('utf-8', 'replace').replace('\r\n', ' ').replace('\n', ' ').strip() for r in regs}: cuenta[t] += 1
        _GENERICAS = {t for t, v in cuenta.items() if v >= 3}
    return _GENERICAS


def frases_de(c, n):
    """(propias, otras): frases inglesas de la conversación c; propias = las que dice n."""
    p = glob.glob(os.path.join(MSG, '*', c + '.msg'))
    if not p: return [], []
    b = open(p[0], 'rb').read(); ne = G.nombres(b); _, regs = msg_y5.leer(b)
    pro, otr = [], []
    for k, r in enumerate(regs):
        i = G.hablante(r); q = ne[i] if i is not None and i != 0xFFFF and i < len(ne) else None
        t = r['texto'].decode('utf-8', 'replace').replace('\r\n', ' ').replace('\n', ' ').strip()
        if len(t) < 15 or t in genericas(): continue
        (pro if q == n else otr).append((f'{c}:{k}:{q}', t))
    return pro, otr


def nombre_en(n, texto, frase=None):
    """¿Sale el nombre n como NOMBRE DE QUIEN HABLA? (28-11: el usuario vio capturas de Dancer donde hablaba Old Woman)
    Tienen que estar todas sus palabras ENTERAS justo antes de la frase (el juego pone el nombre encima del texto)."""
    from rapidfuzz import fuzz
    w = re.sub(r'[^a-z0-9 ]+', ' ', (texto or '').lower()).split()
    pal = [x for x in re.findall(r'[a-z0-9]+', n.lower()) if len(x) >= 2]
    if not pal: return False
    igual = lambda a, b: a == b or (len(a) >= 5 and fuzz.ratio(a, b) >= 95)
    pos = None
    if frase:
        f3 = re.sub(r'[^a-z0-9 ]+', ' ', frase.lower()).split()[:3]
        for k in range(len(w) - len(f3) + 1):
            if f3 and sum(igual(w[k + m], f3[m]) for m in range(len(f3))) >= max(1, len(f3) - 1): pos = k; break
    zona = w[max(0, pos - len(pal) - 3):pos] if pos is not None else w
    if not all(any(igual(x, z) for z in zona) for x in pal): return False
    # (28-11) «Flashy High Schooler» no es «High Schooler»: si hay otro hablante cuyo nombre acaba en este, la palabra
    # de delante no puede ser la suya
    if pos is not None:
        k = pos - len(pal) - 1
        antes = w[k] if k >= 0 else ''
        if antes and antes in palabras_delante(n): return False
    return True


_DELANTE = {}


def palabras_delante(n):
    """Palabras que van delante de n en OTROS nombres de hablante del juego («flashy», «fashionable» para «High Schooler»)."""
    if not _DELANTE:
        for l in open(os.path.join(GG.T, 'hablantes_msg.txt'), encoding='utf-8').read().splitlines()[1:]:
            _DELANTE.setdefault('_todos', []).append(l.split('\t', 1)[1].lower())
    nl = n.lower(); out = set()
    for o in _DELANTE['_todos']:
        if o != nl and o.endswith(' ' + nl):
            out.add(re.findall(r'[a-z0-9]+', o[:-len(nl)])[-1]) if re.findall(r'[a-z0-9]+', o[:-len(nl)]) else None
    return out


def candidatos(c, videos, cache, n=None, momentos=None):
    """Vídeos a probar: el elegido, los otros de su búsqueda y (28-11) búsquedas por el NOMBRE del personaje."""
    import videos_escenas as V
    v = videos.get(c, {}); out = []
    if v.get('video'): out.append(v['video'])
    qs = [v.get('busqueda') or '']
    if n:
        pr = ' '.join((momentos or {}).get(c, {}).get('protagonista', [])).replace('(no habla ningún protagonista)', '')
        qs += [f'Yakuza 5 Remastered {pr} {n}'.replace('  ', ' '), f'Yakuza 5 {n}']
    for q in qs:
        if not q: continue
        res = cache.get(q) if q in cache else V.youtube(q, cache)
        for e in res or []:
            if e.get('url') and 'yakuza' in (e.get('titulo') or '').lower() and '5' in (e.get('titulo') or '') and all(e['url'] != x['url'] for x in out):
                out.append(e)
    return [e for e in out if (e.get('dura') or 0) <= MAX_DURA][:5]


def main():
    import openpyxl
    videos = json.load(open(os.path.join(T, 'videos.json'), encoding='utf-8'))
    cache = json.load(open(os.path.join(T, 'youtube_cache.json'), encoding='utf-8'))
    momentos = json.load(open(os.path.join(T, 'momentos.json'), encoding='utf-8'))
    it = json.load(open(os.path.join(T, 'dialogos.json'), encoding='utf-8'))
    gente = collections.defaultdict(set)
    for x in it: gente[os.path.basename(x['archivo'])[:-4]] |= set(x['gente'])
    ws = openpyxl.load_workbook(GG.XLSX, data_only=True)['Personajes']
    filas = [str(r[0]) for r in ws.iter_rows(min_row=2, values_only=True) if r[0]]
    solo = sys.argv[1:]   # (para probar) solo estas filas
    num = json.load(open(NUM, encoding='utf-8')) if os.path.exists(NUM) else {}
    for k in filas:
        if k not in num: num[k] = max(num.values(), default=0) + 1
    json.dump(num, open(NUM, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    hecho = json.load(open(SAL, encoding='utf-8')) if os.path.exists(SAL) else {}
    os.makedirs(DEST, exist_ok=True)
    aparcados = 0
    for k in filas:
        if solo and k not in solo: continue
        if k in hecho and hecho[k].get('n') and not hecho[k].get('aparcado') and not solo: continue
        n, conv = (k.split(' @ ') + [None])[:2]
        convs = [conv] if conv else sorted(c for c, g in gente.items() if n in g)
        # (28-11, pedido del usuario) las 5 capturas de ESCENAS DISTINTAS y con DIÁLOGOS LARGOS: se juntan las de todas
        # sus conversaciones y luego se reparten: una por escena por vuelta, separadas 30 s si son del mismo vídeo,
        # primero las frases que dice él/ella y las más largas.
        todas = []; usados = []; aparcado = False
        for c in convs[:8]:
            pro, otr = frases_de(c, n)
            if not pro and not otr: continue
            largo = {x[0]: len(x[1]) for x in pro + otr}; propias = {x[0] for x in pro}
            texto_frase = {x[0]: x[1] for x in pro + otr}
            for e in candidatos(c, videos, cache, n, momentos):
                try:
                    r = buscar_en_video(e['url'], pro + otr[:40], max_capturas=40)
                except Aparcado:
                    aparcado = True; continue
                except Exception as ex:
                    if 'BLOQUEO' in str(ex): raise   # YouTube sigue bloqueando: parar (se retoma luego sin perder lo hecho)
                    print('  error', e['url'], str(ex)[:100], flush=True); r = None
                usados.append(e['url'])
                if not r: continue
                if not any(x[2] in propias or nombre_en(n, x[4] if len(x) > 4 else '', texto_frase.get(x[2])) for x in r):
                    print('  descarto', e['url'], '(ni frases suyas ni su nombre)', flush=True); continue
                for x in r:
                    todas.append({'img': x[0], 'seg': x[1], 'frase': x[2], 'parecido': round(x[3]), 'url': e['url'],
                                  'titulo': e.get('titulo'), 'propia': x[2] in propias, 'largo': largo.get(x[2], 0), 'escena': c,
                                  'nombre_visto': nombre_en(n, x[4] if len(x) > 4 else '', texto_frase.get(x[2])), 'texto': texto_frase.get(x[2], '')})
                break   # este vídeo tenía la escena: no hace falta otro para esta conversación
        # primero las que muestran SU NOMBRE en el cuadro de diálogo (pedido del usuario: «verifica si sale el nombre»)
        orden = lambda x: (not x['nombre_visto'], not x['propia'], x['largo'] < 60, -x['largo'], -x['parecido'])
        if any(x['propia'] for x in todas): todas = [x for x in todas if x['propia']]   # (28-11) solo las suyas
        por_escena = collections.defaultdict(list)
        for x in sorted(todas, key=orden): por_escena[x['escena']].append(x)
        caps = []
        while len(caps) < 5 and any(por_escena.values()):
            for esc in sorted(por_escena, key=lambda e: orden(por_escena[e][0]) if por_escena[e] else (True,) * 4):
                if len(caps) >= 5: break
                while por_escena[esc]:
                    x = por_escena[esc].pop(0)
                    if all(not (y['url'] == x['url'] and abs(y['seg'] - x['seg']) < 30) for y in caps):
                        caps.append(x); break
        caps.sort(key=lambda x: (x['escena'], x['seg']))
        carpeta = os.path.join(DEST, '%03d' % num[k])
        if os.path.isdir(carpeta): shutil.rmtree(carpeta)
        if caps: os.makedirs(carpeta, exist_ok=True)   # (28-11) sin fotos NO hay carpeta: va a EN ESPERA (en_espera.py)
        lin = [f'Carpeta {num[k]:03d} — fila del glosario: {k}', '']
        for i, cp in enumerate(caps, 1):
            q = os.path.join(carpeta, f'{num[k]:03d}_{i}.jpg'); shutil.copy(cp['img'], q)
            m, s = divmod(cp['seg'], 60)
            lin.append(f'{i}. escena {cp["escena"]} | {"SALE SU NOMBRE" if cp["nombre_visto"] else "sin su nombre en pantalla"} | {"DICE ÉL/ELLA" if cp["propia"] else "OJO: habla otro (" + cp["frase"].split(":")[-1] + ")"} | vídeo {cp["url"]}&t={cp["seg"]}s ({m}:{s:02d}) | {cp["titulo"]}')
            lin.append(f'   FRASE EN PANTALLA: «{cp.get("texto", "")}»')
        if not caps: lin.append('SIN CAPTURAS: no encontré la escena en los vídeos probados: ' + ', '.join(usados or ['ninguno']))
        if caps: open(os.path.join(carpeta, 'LEEME.txt'), 'w', encoding='utf-8').write('\n'.join(lin) + '\n')
        if aparcado and len(caps) < 3:   # le faltan vídeos por bajar: se repite en la próxima vuelta
            print(f'{num[k]:03d} {k}: APARCADO ({len(caps)} capturas por ahora)', flush=True); aparcados += 1
            if not caps: continue
        hecho[k] = {'carpeta': '%03d' % num[k], 'n': len(caps), 'aparcado': bool(aparcado and len(caps) < 3), 'capturas': [{x: v for x, v in cp.items() if x != 'img'} for cp in caps]}
        json.dump(hecho, open(SAL, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(f'{num[k]:03d} {k}: {len(caps)} capturas', flush=True)
    print('fin:', sum(1 for v in hecho.values() if v['n']), 'con capturas de', len(filas), '| aparcados', aparcados, flush=True)
    if aparcados: sys.exit(3)   # el lanzador espera y repite


if __name__ == '__main__':
    main()

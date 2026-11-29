# -*- coding: utf-8 -*-
"""(claude1, 28-11-2026) Pedido del usuario: para cada personaje sin confirmar del glosario, un VÍDEO de YouTube del momento
en que sale su conversación, para verlo y confirmar si es hombre o mujer.
1) Subhistoria de cada conversación: boot_en/substory.bin (por paso: TITLE, PLACE, EXPLANATION) -> se comparan los nombres
   de la conversación (quién habla y nombres propios del texto) con el título y los objetivos de cada subhistoria de esa
   ciudad; el número del modelo (c_em_sb08_... = subhistoria 8 de Saejima) cuenta como pista.
2) Si no es subhistoria: el capítulo por el modelo (p3c1 = parte 3 capítulo 1) o el protagonista y el sitio.
3) Busca en YouTube con yt-dlp (sin cuenta) y guarda el primer vídeo cuyo título encaja.
  python -X utf8 videos_escenas.py  -> trabajo/genero_cine_2711/videos.json (por conversación)
"""
import collections, glob, importlib.util, json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glosario_genero as GG

T = GG.T
HT = r'C:\Mods\yakuza5\entrega_en_curso\Herramientas para traduccion\herramienta_traduccion.py'
SUB = r'C:\Mods\yakuza5\trabajo\extraido\bootpar_boot_en\boot_en\substory.bin'
CACHE = os.path.join(T, 'youtube_cache.json')
PROTA_LETRA = {'a': 'Kiryu', 'b': 'Saejima', 'c': 'Haruka', 'd': 'Akiyama', 'e': 'Shinada'}
CIUDAD_PROTA = {'Nagasugai': 'Kiryu', 'Tsukimino': 'Saejima', 'Sotenbori': 'Haruka/Akiyama', 'Kineicho': 'Shinada', 'Kamurocho': 'final'}
PARTE = {'1': 'Kiryu', '2': 'Saejima', '3': 'Haruka y Akiyama', '4': 'Shinada', '5': 'Final'}
VACIAS = {'the', 'and', 'you', 'that', 'this', 'with', 'for', 'are', 'was', 'have', 'what', 'just', 'your', 'from', 'but', 'not',
          'all', 'can', 'get', 'got', 'out', 'him', 'her', 'his', 'she', 'they', 'there', 'here', 'yeah', 'okay', 'well', 'right',
          'kiryu', 'saejima', 'haruka', 'akiyama', 'shinada', 'san', 'chan', 'kun', 'sama', 'mr', 'ms', 'oh', 'hey', 'huh', 'um'}


def subhistorias():
    spec = importlib.util.spec_from_file_location('ht', HT); ht = importlib.util.module_from_spec(spec)
    sys.argv, viejo = [HT], sys.argv
    try: spec.loader.exec_module(ht)
    finally: sys.argv = viejo
    t = ht.tabla_leer(open(SUB, 'rb').read())
    col = {c['nombre']: c for c in t['cols']}
    dec = lambda x: x.decode('utf-8', 'replace').strip()
    tit = col['TITLE']; pla = col['PLACE']; exp = col['EXPLANATION']
    out = collections.OrderedDict()
    for f in range(t['nf']):
        ti = dec(tit['dicc'][tit['indices'][f]]); pl = dec(pla['dicc'][pla['indices'][f]])
        o = out.setdefault(ti, {'ciudad': pl, 'texto': ti, 'n': len(out) + 1})
        o['texto'] += ' ' + dec(exp['filas'][f]) if 'filas' in exp else ''
    return out


def palabras(t):
    return {w.lower() for w in re.findall(r"[A-Z][a-z]{2,}(?:-[a-z]+)?", t or '') if w.lower() not in VACIAS}


def youtube(q, cache):
    if q in cache: return cache[q]
    import yt_dlp
    try:
        with yt_dlp.YoutubeDL({'quiet': True, 'extract_flat': True, 'skip_download': True, 'no_warnings': True}) as y:
            r = y.extract_info('ytsearch5:' + q, download=False)
        res = [{'titulo': e.get('title'), 'url': e.get('url'), 'dura': e.get('duration')} for e in r.get('entries', [])]
    except Exception as e:
        res = [{'error': str(e)[:120]}]
    cache[q] = res; json.dump(cache, open(CACHE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    time.sleep(1.5)
    return res


def main():
    import openpyxl
    S = subhistorias()
    titulos = list(S)
    mods = json.load(open(os.path.join(T, 'modelos_conversacion.json'), encoding='utf-8'))
    mom = json.load(open(os.path.join(T, 'momentos.json'), encoding='utf-8'))
    it = json.load(open(os.path.join(T, 'dialogos.json'), encoding='utf-8'))
    gente = collections.defaultdict(set); texto = collections.defaultdict(str)
    for x in it:
        c = os.path.basename(x['archivo'])[:-4]; gente[c] |= set(x['gente']); texto[c] += ' ' + x['en'] + ' ' + ' '.join(x.get('antes', []))
    ws = openpyxl.load_workbook(GG.XLSX, data_only=True)['Personajes']
    filas = [str(r[0]) for r in ws.iter_rows(min_row=2, values_only=True) if r[0]]
    cache = json.load(open(CACHE, encoding='utf-8')) if os.path.exists(CACHE) else {}
    out = {}
    for k in filas:
        n, conv = (k.split(' @ ') + [None])[:2]
        convs = [conv] if conv else sorted(c for c, g in gente.items() if n in g)
        for c in convs[:3]:
            if c in out: continue
            mo = mom.get(c, {}); ms = mods.get(c, {}).get('modelos', [])
            ciudad = next((x for x in CIUDAD_PROTA if x in mo.get('lugar', '')), None)
            pal = palabras(texto[c]) | {w.lower() for g in gente[c] for w in re.findall(r'[A-Za-z]{3,}', g)} - VACIAS
            # pista del número del modelo: s[a-e]NN
            pista = {}
            for m in ms:
                q = re.search(r'_s([a-e])(\d\d)_', m)
                if q: pista[PROTA_LETRA[q.group(1)]] = int(q.group(2))
            mejor = []
            for ti, v in S.items():
                if ciudad and v['ciudad'] != ciudad: continue
                comun = pal & palabras(v['texto'])
                sc = len(comun)
                if sc: mejor.append((sc, ti, sorted(comun)[:5]))
            mejor.sort(reverse=True)
            donde, q, seguro = None, None, ''
            if mejor and (len(mejor) == 1 or mejor[0][0] > mejor[1][0]):
                donde = f'subhistoria «{mejor[0][1]}» ({S[mejor[0][1]]["ciudad"]})'; seguro = 'coinciden los nombres ' + ', '.join(mejor[0][2])
                q = f'Yakuza 5 Remastered substory {mejor[0][1]}'
            if not donde:
                cap = next((re.search(r'_p(\d)c?(\d)?', m) for m in ms if re.search(r'_p(\d)c(\d)', m)), None)
                if cap:
                    donde = f'historia principal, parte {cap.group(1)} ({PARTE.get(cap.group(1), "")}), capítulo {cap.group(2)}'
                    q = f'Yakuza 5 Remastered Part {cap.group(1)} Chapter {cap.group(2)} {PARTE.get(cap.group(1), "")}'
                    seguro = 'por el modelo ' + next(m for m in ms if re.search(r'_p(\d)c(\d)', m))
            if not donde and mejor:
                donde = 'subhistoria (dudosa): ' + ' o '.join(f'«{x[1]}»' for x in mejor[:2]); seguro = 'empate de nombres'
                q = f'Yakuza 5 Remastered substory {mejor[0][1]}'
            if not donde:
                donde = f'{"/".join(mo.get("protagonista", []))} en {mo.get("lugar", "¿?")}'
                q = f'Yakuza 5 Remastered {" ".join(mo.get("protagonista", []))} {n}'
            vids = youtube(q, cache) if q else []
            ok = [v for v in vids if v.get('url') and 'yakuza' in (v.get('titulo') or '').lower() and ('5' in (v.get('titulo') or ''))]
            if donde.startswith('subhistoria «'):
                t0 = mejor[0][1].lower()
                ok = [v for v in ok if all(w in (v['titulo'] or '').lower() for w in re.findall(r'[a-z]{4,}', t0)[:2])] or ok
            out[c] = {'donde': donde, 'por_que': seguro, 'busqueda': q,
                      'video': ok[0] if ok else None,
                      'buscar_en_youtube': 'https://www.youtube.com/results?search_query=' + __import__('urllib.parse').parse.quote_plus(q or ''),
                      'empieza': mo.get('empieza', ''), 'empieza_es': mo.get('empieza_es', '')}
            print(len(out), c, '->', donde[:70], '|', (ok[0]['titulo'][:50] if ok else 'sin vídeo'), flush=True)
    json.dump(out, open(os.path.join(T, 'videos.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('conversaciones:', len(out), '| con vídeo:', sum(1 for v in out.values() if v['video']), '->', os.path.join(T, 'videos.json'))


if __name__ == '__main__':
    main()

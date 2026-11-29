# -*- coding: utf-8 -*-
"""(claude1, 27-11-2026) Pregunta a GEMINI CON BÚSQUEDA DE GOOGLE el género de cada personaje NO confirmado del glosario
(pedido del usuario: «busca en qué parte de Yakuza 5 sale, ponle una imagen y una columna Gemini con su opinión; solo los no
confirmados; que confirmen en la web»). Clave: GEMINI_API_KEY del entorno (nunca en archivos).
Guarda cada respuesta en trabajo/genero_cine_2711/ia_gemini.json (se puede cortar y seguir: no repite las hechas) y la imagen
que encuentre en trabajo/genero_cine_2711/ia_fotos/. Luego glosario_genero.py pone las columnas O (Gemini) y P (fuentes).
  python consultar_ia_glosario.py [máximo]
"""
import io, json, os, re, sys, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glosario_genero as GG

T = GG.T
SAL = os.path.join(T, 'ia_gemini.json')
FOT = os.path.join(T, 'ia_fotos')
MODELO = os.environ.get('MODELO_GEMINI', 'gemini-3.5-flash')
PROMPT = '''Eres un experto en la saga Yakuza (Ryu Ga Gotoku). Necesito saber si un personaje de YAKUZA 5 (Remastered) es
HOMBRE o MUJER, para una traducción al español. BUSCA EN LA WEB (wiki de Yakuza en Fandom, guías, vídeos) información de
este personaje EN YAKUZA 5. No inventes: si no lo encuentras, di «?».
Datos del juego:
- nombre interno (inglés): {n}
- nombre en el juego (español / japonés): {b}
- lo que dice o le dicen (frases del juego, con lo de antes):
{ctx}
Responde SOLO con un JSON: {{"genero": "H" o "M" o "?", "seguridad": "alta" o "media" o "baja",
"quien_es": "quién es y en qué parte de Yakuza 5 sale (capítulo, subhistoria, minijuego), en español, 1 frase",
"motivo": "por qué crees ese género (qué encontraste), en español, 1 frase",
"imagen": "URL directa de una imagen del personaje (jpg/png) si la encontraste, si no vacío"}}'''


def preguntar(prompt):
    from google import genai
    from google.genai import types
    cli = genai.Client(http_options=types.HttpOptions(timeout=240000))
    r = cli.models.generate_content(model=MODELO, contents=prompt, config=types.GenerateContentConfig(
        tools=[types.Tool(google_search=types.GoogleSearch())], temperature=0.2))
    fuentes = []
    try:
        for ch in r.candidates[0].grounding_metadata.grounding_chunks or []:
            if ch.web: fuentes.append((ch.web.title or '', ch.web.uri or ''))
    except (AttributeError, IndexError, TypeError):
        pass
    t = re.sub(r'^```(?:json)?|```$', '', (r.text or '').strip()).strip()
    m = re.search(r'\{.*\}', t, re.S)
    return json.loads(m.group(0)) if m else None, fuentes


def bajar_imagen(url, nombre):
    if not url or not url.startswith('http'): return ''
    try:
        from PIL import Image
        q = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        b = urllib.request.urlopen(q, timeout=30).read()
        im = Image.open(io.BytesIO(b)).convert('RGB')
        if min(im.size) < 40: return ''
        os.makedirs(FOT, exist_ok=True)
        p = os.path.join(FOT, re.sub(r'[^\w\-]+', '_', nombre)[:60] + '.png'); im.save(p); return p
    except Exception:
        return ''


def main(maximo=10 ** 9):
    import openpyxl
    hechos = json.load(open(SAL, encoding='utf-8')) if os.path.exists(SAL) else {}
    conf = GG.leer()
    ws = openpyxl.load_workbook(GG.XLSX, data_only=True).active
    filas = [[c.value for c in row] for row in ws.iter_rows(min_row=2)]
    pend = [r for r in filas if r[0] and not conf.get(str(r[0]), ('', False))[1] and str(r[0]) != 'Player' and str(r[0]) not in hechos]
    print(len(pend), 'pendientes (sin confirmar);', len(hechos), 'ya hechos', flush=True)
    n = 0
    for r in pend[:maximo]:
        clave = str(r[0])
        ctx = '\n'.join(x for x in [str(r[9] or ''), str(r[12] or '')[:1200], str(r[8] or '')[:300]] if x.strip()) or '(sin frases)'
        for intento in range(4):
            try:
                res, fuentes = preguntar(PROMPT.format(n=clave.split(' @ ')[0], b=r[1] or '-', ctx=ctx))
                break
            except Exception as e:
                s = str(e)
                if '429' in s or 'RESOURCE_EXHAUSTED' in s:
                    print('cuota: espero 60 s', flush=True); time.sleep(60); continue
                print('error', clave, s[:150], flush=True); res, fuentes = None, []; time.sleep(5); break
        else:
            print('sin cuota: paro', flush=True); break
        if res is None: res = {'genero': '?', 'seguridad': 'baja', 'quien_es': '', 'motivo': 'sin respuesta', 'imagen': ''}
        res['fuentes'] = fuentes[:4]; res['foto'] = bajar_imagen(res.get('imagen', ''), clave)
        hechos[clave] = res; n += 1
        json.dump(hechos, open(SAL, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(n, clave, '->', res.get('genero'), res.get('seguridad'), '|', (res.get('quien_es') or '')[:70], flush=True)
        time.sleep(2)
    print('hecho:', len(hechos), '->', SAL, flush=True)


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 10 ** 9)

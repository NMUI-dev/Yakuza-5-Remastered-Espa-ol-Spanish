# -*- coding: utf-8 -*-
"""(claude1, 27-11-2026) Pedido del usuario: saber el sexo de cada personaje por su MODELO 3D (c_am = hombre, c_aw = mujer) y
ver imágenes grandes de los modelos; «si no, dile a un modelo gratuito que ayude».
Pregunta a los ayudantes GRATUITOS (Gemini con búsqueda de Google; si no hay cuota, OpenRouter :free) por documentación del
formato. NO se fía de lo que digan: claude1 comprueba cada dato contra los archivos del juego.
Claves: GEMINI_API_KEY / OPENROUTER_API_KEY del entorno (nunca en archivos).
  python -X utf8 ayuda_ia_modelos.py   -> trabajo/modelos_ia/respuestas.json (+ .txt legible)
"""
import json, os, re, sys, time, urllib.request

SAL = r'C:\Mods\yakuza5\trabajo\modelos_ia'
CONTEXTO = '''Juego: YAKUZA 5 REMASTERED para PC (Steam, motor viejo de RGG, datos big endian, archivos .par con compresión SLLZ).
Lo que ya sabemos (comprobado en los archivos):
- data/chara_common/info.bin: lista de modelos de personaje (registros de 32 bytes, nombre ASCII tipo c_am_..., c_aw_...,
  c_em_..., c_ew_..., c_cm_..., c_cw_...; "m" = hombre, "w" = mujer), con un número de 2 bytes pegado al nombre.
- data/chara/{face,tops,btms,hair,adv,auth,wdr}/<modelo>/mesh.par: piezas de los modelos (los NPC se arman con cara+arriba+abajo+pelo).
- data/chara_arc/stid_st_<zona>.par: modelos por zona.
- data/wdr_par_en/wdr.par -> wdr_en/msg/uidXXXXXXXX.msg (textos de cada conversación con un NPC, con los nombres de quien habla)
  y wdr_en/pac/pac_STID_<zona>.bin (cabecera u16 n; en 0x8 una tabla de n entradas de 16 bytes: id u32 = el uid de la
  conversación, offA u32, offB u32, lenA u16, lenB u16; el bloque es un guion por instrucciones, p. ej. bytes "03 01 06 64 43 01").
- data/stage/<ZONA>/... .par: escenarios.
Problema: no encontramos DÓNDE el juego dice qué NPC (qué modelo) dice cada conversación uidXXXXXXXX.'''

PREGUNTAS = {
    'enlace_npc_conversacion': CONTEXTO + '''

PREGUNTA: busca en la web (foros y wikis de modding de Yakuza / Ryu Ga Gotoku: GitHub, Reddit r/YakuzaModding,
"Yakuza modding wiki", herramientas de SutandoTsukai181, Kaplas, theturboturnip, ParManager, RGG Studio modding Discord)
cómo se define en Yakuza 5 (o Yakuza 0 / Kiwami / Ishin, mismo motor) la COLOCACIÓN de los NPC con los que se habla: qué
archivo une el NPC (su modelo de personaje) con su conversación (uid / talk id / "wdr" / "pac" / "people" / "npc" / "spawn").
Di el nombre del archivo, el formato si está documentado, y las URL donde lo viste. Si no lo encuentras, dilo: NO inventes.''',
    'ver_modelos': CONTEXTO + '''

PREGUNTA: busca en la web qué herramientas sirven HOY para abrir y renderizar los modelos de personaje (GMD dentro de
mesh.par) de YAKUZA 5 REMASTERED: ¿el complemento de Blender "yk_gmd_io" (theturboturnip) importa los GMD de Yakuza 5
Remastered (motor viejo)? ¿qué versión y qué pasos (extraer el .par con ParTool o ParManager, descomprimir SLLZ, importar)?
¿hay que cargar también la textura (.dds en el .par) y el esqueleto? Da las URL exactas de descarga y la documentación.
Si no lo encuentras, dilo: NO inventes.''',
}


def clave(n):
    v = os.environ.get(n)
    if v: return v
    import subprocess
    return subprocess.run(['powershell', '-NoProfile', '-Command', f"[Environment]::GetEnvironmentVariable('{n}','User')"],
                          capture_output=True, text=True).stdout.strip()


def gemini(prompt):
    from google import genai
    from google.genai import types
    cli = genai.Client(api_key=clave('GEMINI_API_KEY'), http_options=types.HttpOptions(timeout=240000))
    for modelo in ('gemini-3.8-flash', 'gemini-3.5-flash', 'gemini-3.7-flash'):
        try:
            r = cli.models.generate_content(model=modelo, contents=prompt, config=types.GenerateContentConfig(
                tools=[types.Tool(google_search=types.GoogleSearch())], temperature=0.2))
            fu = []
            try:
                for ch in r.candidates[0].grounding_metadata.grounding_chunks or []:
                    if ch.web: fu.append((ch.web.title or '', ch.web.uri or ''))
            except (AttributeError, IndexError, TypeError):
                pass
            if r.text: return modelo, r.text, fu
        except Exception as e:
            print('gemini', modelo, str(e)[:120], flush=True)
    return None


def openrouter(prompt):
    k = clave('OPENROUTER_API_KEY')
    # (27-11) lista de gratis vigente: curl https://openrouter.ai/api/v1/models | ids que acaban en :free
    for modelo in ('nvidia/nemotron-3-ultra-550b-a55b:free', 'baidu/ernie-5.5-flash-preview:free', 'google/gemma-4-26b-a4b-it:free',
                   'google/gemma-4-31b-it:free'):
        try:
            q = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions', method='POST',
                                       headers={'Authorization': 'Bearer ' + k, 'Content-Type': 'application/json'},
                                       data=json.dumps({'model': modelo, 'messages': [{'role': 'user', 'content': prompt}]}).encode())
            r = json.loads(urllib.request.urlopen(q, timeout=300).read())
            t = r['choices'][0]['message']['content']
            if t: return modelo + ' (SIN búsqueda web: de memoria, comprobar todo)', t, []
        except Exception as e:
            print('openrouter', modelo, str(e)[:120], flush=True)
    return None


def main():
    os.makedirs(SAL, exist_ok=True)
    p = os.path.join(SAL, 'respuestas.json')
    hechos = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
    for k, pr in PREGUNTAS.items():
        if k in hechos: continue
        res = gemini(pr) or openrouter(pr)
        if not res: print('nadie respondió a', k, flush=True); continue
        hechos[k] = {'modelo': res[0], 'texto': res[1], 'fuentes': res[2]}
        json.dump(hechos, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('respondió', res[0], 'a', k, flush=True)
    with open(os.path.join(SAL, 'respuestas.txt'), 'w', encoding='utf-8') as f:
        for k, v in hechos.items():
            f.write(f'===== {k} ({v["modelo"]})\n{v["texto"]}\nFUENTES:\n' + '\n'.join(f'- {a} {b}' for a, b in v['fuentes']) + '\n\n')
    print('fin', flush=True)


if __name__ == '__main__':
    main()

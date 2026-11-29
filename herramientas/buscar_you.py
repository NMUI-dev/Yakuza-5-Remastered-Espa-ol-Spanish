# -*- coding: utf-8 -*-
"""(claude1, 27-11-2026) Busca en la WEB (API de You.com) el género de los personajes del glosario que siguen sin datos.
Clave: YDC_API_KEY del entorno del usuario de Windows (nunca en archivos). Para cada personaje hace 2 búsquedas (inglés y
japonés) y guarda SOLO los trozos de página donde sale su nombre junto a he/she/his/her (o 男/女/彼女), con la URL.
No decide nada: la salida trabajo/genero_cine_2711/web_you.json la revisa claude1 contra el texto del juego.
  python buscar_you.py "Nombre1|japonés1" "Nombre2|japonés2" ...
"""
import json, os, re, sys, time, urllib.parse, urllib.request

SAL = r'C:\Mods\yakuza5\trabajo\genero_cine_2711\web_you.json'
H = re.compile(r"\b(he|him|his|himself|man|boy|guy|brother|father|son|husband|boyfriend)\b", re.I)
M = re.compile(r"\b(she|her|hers|herself|woman|girl|lady|sister|mother|daughter|wife|girlfriend|hostess)\b", re.I)


def clave():
    k = os.environ.get('YDC_API_KEY')
    if not k:
        import winreg
        k = winreg.QueryValueEx(winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Environment'), 'YDC_API_KEY')[0]
    return k


def buscar(q, k):
    url = 'https://ydc-index.io/v1/search?' + urllib.parse.urlencode({'query': q, 'count': 10})
    r = urllib.request.urlopen(urllib.request.Request(url, headers={'X-API-Key': k, 'User-Agent': 'glosario-y5'}), timeout=60)
    return json.loads(r.read()).get('results', {}).get('web', [])


def trozos(res, nombre, jp):
    out = []
    pat = re.compile(re.escape(nombre.split()[0]) + ('|' + re.escape(jp) if jp else ''), re.I)
    for w in res:
        for s in [w.get('description', '')] + w.get('snippets', []):
            for frase in re.split(r'(?<=[.!?。])\s+', s):
                if pat.search(frase) and (H.search(frase) or M.search(frase) or re.search('彼女|女性|男性|少女|青年', frase)):
                    out.append({'url': w.get('url'), 'titulo': w.get('title'), 'frase': frase[:300],
                                'H': len(H.findall(frase)), 'M': len(M.findall(frase))})
    return out


def main(lista):
    k = clave(); d = json.load(open(SAL, encoding='utf-8')) if os.path.exists(SAL) else {}
    for it in lista:
        n, _, jp = it.partition('|')
        if n in d: continue
        hall = []
        for q in (f'"{n}" Yakuza 5', f'龍が如く5 {jp}' if jp else f'"{n}" Yakuza 5 substory'):
            try: hall += trozos(buscar(q, k), n, jp)
            except Exception as e: print('error', n, str(e)[:120]); time.sleep(3)
            time.sleep(1)
        d[n] = hall
        json.dump(d, open(SAL, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(n, len(hall), 'trozos', flush=True)


if __name__ == '__main__':
    main(sys.argv[1:])

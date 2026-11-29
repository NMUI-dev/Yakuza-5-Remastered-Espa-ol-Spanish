# -*- coding: utf-8 -*-
r"""(claude1, 28-11-2026) Pedido del usuario: «con lo aprendido, ¿puedes descubrir si es hombre o mujer? dame en el glosario
solo lo que de verdad necesites mi ayuda». Un modelo GRATUITO con visión (OpenRouter) mira la captura donde sale el
NOMBRE del personaje encima del diálogo y dice si quien habla es hombre o mujer, cómo va vestido y si se ve claro.
Se MIDE primero contra los 18 que confirmó el usuario viendo esas mismas fotos (capturas_confirmados.json).
Clave: OPENROUTER_API_KEY del entorno de usuario (nunca en archivos).
  python -X utf8 sexo_por_foto.py prueba      -> contra los confirmados
  python -X utf8 sexo_por_foto.py pendientes  -> los del glosario del usuario con capturas -> trabajo/genero_cine_2711/sexo_por_foto.json
"""
import base64, io, json, os, re, subprocess, sys, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glosario_genero as GG

T = GG.T
MODELOS = ['nvidia/nemotron-3.5-super-vl:free']
SAL = os.path.join(T, 'sexo_por_foto.json')
PREGUNTA = '''This is a screenshot of the video game Yakuza 5. A dialogue box at the bottom shows the NAME of the character
who is speaking ("{n}") above the text. Look at the character who is speaking (the one on screen talking, usually facing the
camera; NOT the protagonist seen from behind). Answer ONLY with JSON:
{{"visible": true/false (is the speaking character clearly visible?), "sexo": "H" (man) or "M" (woman) or "?",
"seguridad": "alta"/"media"/"baja", "descripcion": "short description IN SPANISH of the speaking character: age, clothes, hair"}}'''


def clave():
    v = os.environ.get('OPENROUTER_API_KEY')
    if v: return v
    return subprocess.run(['powershell', '-NoProfile', '-Command', "[Environment]::GetEnvironmentVariable('OPENROUTER_API_KEY','User')"],
                          capture_output=True, text=True).stdout.strip()


def preguntar(img, n):
    from PIL import Image
    im = Image.open(img).convert('RGB'); b = io.BytesIO(); im.save(b, 'JPEG', quality=85)
    url = 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()
    for m in MODELOS:
        for intento in range(3):
            try:
                q = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions', method='POST',
                    headers={'Authorization': 'Bearer ' + clave(), 'Content-Type': 'application/json'},
                    data=json.dumps({'model': m, 'temperature': 0, 'messages': [{'role': 'user', 'content': [
                        {'type': 'text', 'text': PREGUNTA.format(n=n)}, {'type': 'image_url', 'image_url': {'url': url}}]}]}).encode())
                t = json.loads(urllib.request.urlopen(q, timeout=180).read())['choices'][0]['message']['content']
                j = re.search(r'\{.*\}', t, re.S)
                if j: return json.loads(j.group(0)), m
            except Exception as e:
                print('   ', m, str(e)[:100], flush=True); time.sleep(8)
    return None, None


def fotos_de(v, carpeta=None):
    """Capturas donde SALE SU NOMBRE (las que sirven para saber quién habla)."""
    out = []
    for i, x in enumerate(v.get('capturas', []), 1):
        if not x.get('nombre_visto'): continue
        p = os.path.join(carpeta, f'{i}.jpg') if carpeta else None
        if p and os.path.exists(p): out.append(p)
    return out


def main(modo):
    hecho = json.load(open(SAL, encoding='utf-8')) if os.path.exists(SAL) else {}
    if modo == 'prueba':
        arch = json.load(open(os.path.join(T, 'capturas_confirmados.json'), encoding='utf-8'))
        conf = GG.leer()
        ok = mal = nada = 0
        for k, v in arch.items():
            fs = fotos_de(v, v.get('carpeta_confirmada'))
            if not fs: print('  sin foto con nombre:', k); nada += 1; continue
            r, m = preguntar(fs[0], k.split(' @ ')[0])
            g = conf.get(k, ('?',))[0]
            d = (r or {}).get('sexo', '?')
            if d == g: ok += 1
            elif d in ('H', 'M'): mal += 1
            else: nada += 1
            print(f'{"OK " if d == g else "MAL" if d in "HM" else "?? "} {k}: usuario {g} | foto {d} ({(r or {}).get("seguridad")}) {(r or {}).get("descripcion", "")[:90]}', flush=True)
        print('contra el usuario: acierta', ok, '| falla', mal, '| no sabe / sin foto', nada)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'prueba')

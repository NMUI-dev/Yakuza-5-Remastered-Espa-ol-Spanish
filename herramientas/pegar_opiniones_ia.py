# -*- coding: utf-8 -*-
"""(claude1, 27-11-2026) Mete en el glosario las respuestas que el usuario trae de SUS IA (Gemini, Grok, Perplexity, You.com...).
Las IA responden a PREGUNTA_PARA_IAS.txt con líneas «NOMBRE | H/M/? | dónde sale | prueba | URL». El usuario pega el texto en
un archivo y se guarda en trabajo/genero_cine_2711/ia_opiniones.json (clave = nombre de la IA). glosario_genero.py lo pone en
su columna. Sin URL no cuenta como prueba (se marca «sin fuente»).
  python pegar_opiniones_ia.py <ia> <archivo_con_el_texto>
"""
import json, os, re, sys

T = r'C:\Mods\yakuza5\trabajo\genero_cine_2711'
SAL = os.path.join(T, 'ia_opiniones.json')


def leer(texto):
    out = {}
    for l in texto.splitlines():
        l = l.strip().strip('|').strip()
        p = [x.strip(' *`') for x in l.split('|')]; p[0] = p[0].lstrip('-•*0123456789. ').strip(' *')
        if len(p) < 2 or p[1].upper()[:1] not in 'HM?' or not p[0] or p[0].lower().startswith(('nombre', '---')): continue
        g = p[1].upper()[:1]
        url = next((m.group(0) for x in p for m in [re.search(r'https?://\S+', x)] if m), '')
        out[re.sub(r'\s*\(.*\)$', '', p[0])] = {'genero': g, 'donde': p[2] if len(p) > 2 else '',
                                                 'prueba': p[3] if len(p) > 3 else '', 'url': url}
    return out


def main(ia, archivo):
    d = json.load(open(SAL, encoding='utf-8')) if os.path.exists(SAL) else {}
    nuevos = leer(open(archivo, encoding='utf-8').read())
    zona = d.setdefault(ia.lower(), {})
    for n, v in nuevos.items():
        zona[n] = v['genero'] + ('' if v['url'] else ' (sin fuente)') + (f" | {v['donde']} | {v['prueba']} | {v['url']}" if v['donde'] or v['url'] else '')
    json.dump(d, open(SAL, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(nuevos), 'respuestas de', ia, '->', SAL)
    for n, v in nuevos.items(): print(' ', n, v['genero'], 'CON fuente' if v['url'] else 'SIN fuente')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])

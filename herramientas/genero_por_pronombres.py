# -*- coding: utf-8 -*-
"""(claude1, 27-11-2026) Género de un personaje sacado del PROPIO TEXTO INGLÉS del juego (no de memoria):
en cada frase donde sale el nombre, el primer pronombre de 3.ª persona que viene detrás (he/him/his/himself contra
she/her/hers/herself, hasta 12 palabras y sin cambiar de frase) y los tratamientos (Mr./Mrs./Ms./Miss + nombre).
Se da por bueno solo con 3 votos o más y al menos el 85 % hacia un lado; si no, queda «?».
  import genero_por_pronombres as P; P.votos(['Ayanokoji', ...]) -> {nombre: (H, M, decisión)}
"""
import json, re, collections

TEXTOS = r'C:\Mods\yakuza5\trabajo\textos_en.jsonl'
HE = {'he', 'him', 'his', 'himself', "he's", "he'd", "he'll"}
SHE = {'she', 'her', 'hers', 'herself', "she's", "she'd", "she'll"}


def _frases():
    for l in open(TEXTOS, encoding='utf-8'):
        t = json.loads(l)['t']
        t = re.sub(r'<[^>]*>', ' ', t).replace('\r', ' ').replace('\n', ' ')
        for s in re.split(r'(?<=[.!?])\s+', t):
            yield s


def votos(nombres, minimo=3, parte=0.85):
    nombres = [n for n in nombres if n and len(n) >= 3]
    pat = {n: re.compile(r'(?<![A-Za-z])' + re.escape(n) + r'(?![A-Za-z])') for n in nombres}
    v = collections.defaultdict(lambda: [0, 0])
    for s in _frases():
        for n, p in pat.items():
            m = p.search(s)
            if not m: continue
            antes = s[max(0, m.start() - 6):m.start()].lower()
            if re.search(r'\bmr\.\s*$', antes): v[n][0] += 1
            if re.search(r'\b(mrs|ms|miss)\.?\s*$', antes): v[n][1] += 1
            pal = re.findall(r"[a-z']+", s[m.end():].lower())[:12]
            for w in pal:
                if w in HE: v[n][0] += 1; break
                if w in SHE: v[n][1] += 1; break
    out = {}
    for n in nombres:
        h, m = v[n]
        t = h + m
        d = 'H' if t >= minimo and h / t >= parte else 'M' if t >= minimo and m / t >= parte else '?'
        out[n] = (h, m, d)
    return out

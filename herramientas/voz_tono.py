# -*- coding: utf-8 -*-
"""(claude1, 27-11-2026) ¿HOMBRE o MUJER dice este subtítulo? Mide el tono de la voz (frecuencia fundamental) en el audio de
la cinemática mientras se ve el subtítulo. Hombre: ~85-155 Hz; mujer: ~165-300 Hz.
Audio de cada escena: strmen\\auth_<escena>.hca (escenas del motor) o mvstm\\<escena>.usm (vídeos). Los tiempos del
subtítulo son fotogramas a 29,97 por segundo desde el principio del audio (comprobado con a1010.usm y la grabación, 27-11).
  python voz_tono.py <carpeta data del juego> <escena> <desde> <hasta> [<desde> <hasta> ...]   (en fotogramas)
  o como módulo: tono(data, escena, desde, hasta) -> (Hz mediana o None, % de tramos con voz)
"""
import os, subprocess, sys, functools
import numpy as np

FPS = 30000 / 1001
SR = 16000
FFMPEG = r'D:\ffmpeg\bin\ffmpeg.exe'


@functools.lru_cache(maxsize=4)
def audio(data, escena):
    e = escena.lower()
    for p in (os.path.join(data, 'strmen', f'auth_{e}.hca'), os.path.join(data, 'mvstm', f'{e}.usm')):
        if os.path.exists(p):
            # la voz va sola en UN canal (en auth_c3010.hca, el 2.º: medido el 27-11 contra los tiempos de los subtítulos):
            # se toma el canal con más energía
            n = canales(p)
            r = subprocess.run([FFMPEG, '-v', 'error', '-i', p, '-vn', '-ac', str(n), '-ar', str(SR), '-f', 'f32le', '-'],
                               stdin=subprocess.DEVNULL, stdout=subprocess.PIPE)
            x = np.frombuffer(r.stdout, np.float32).reshape(-1, n)
            return np.ascontiguousarray(x[:, int(np.argmax((x ** 2).mean(0)))])
    return None


def canales(p):
    r = subprocess.run([FFMPEG.replace('ffmpeg.exe', 'ffprobe.exe'), '-v', 'error', '-select_streams', 'a:0', '-show_entries',
                        'stream=channels', '-of', 'csv=p=0', p], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, text=True)
    try: return int(r.stdout.strip().split()[0])
    except (ValueError, IndexError): return 2


def tono(data, escena, desde, hasta):
    x = audio(data, escena)
    if x is None: return None, 0
    a, b = int(desde / FPS * SR), int(hasta / FPS * SR)
    s = x[a:b]
    if len(s) < SR // 4: return None, 0
    w, h = int(0.04 * SR), int(0.01 * SR)
    lmin, lmax = SR // 400, SR // 70
    f0 = []; n = 0
    umbral = 0.02 * np.max(np.abs(x)) if len(x) else 0
    for i in range(0, len(s) - w, h):
        fr = s[i:i + w] - s[i:i + w].mean(); n += 1
        if np.sqrt(np.mean(fr ** 2)) < umbral: continue
        ac = np.correlate(fr, fr, 'full')[w - 1:]
        if ac[0] <= 0: continue
        ac = ac / ac[0]
        k = lmin + int(np.argmax(ac[lmin:lmax]))
        if ac[k] > 0.55: f0.append(SR / k)
    if not f0: return None, 0
    f0 = np.array(f0)
    return float(np.median(f0)), round(100 * len(f0) / max(n, 1))


def sexo(hz, voz=100):
    # medido en C3010 (27-11): Kiryu 75-92 Hz, Mirei Park 148-200 Hz; con menos de 10 % de tramos con voz no vale
    if hz is None or voz < 10: return '?'
    return 'H' if hz < 125 else 'M' if hz > 140 else '?'


if __name__ == '__main__':
    data, escena, *t = sys.argv[1:]
    for a, b in zip(t[::2], t[1::2]):
        hz, v = tono(data, escena, int(a), int(b))
        print(escena, a, b, 'Hz', None if hz is None else round(hz), 'voz %', v, sexo(hz, v))

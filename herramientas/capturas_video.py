# -*- coding: utf-8 -*-
"""(claude1, 28-11-2026) Capturas de la ESCENA de cada conversación sacadas de vídeos de YouTube (pedido del usuario: «me das
imágenes del momento, en carpetas, máximo 5»). Baja el vídeo en 480p (yt-dlp), saca un fotograma cada PASO segundos (ffmpeg),
lee el texto de la pantalla con el OCR de Windows (en-US) y busca las frases INGLESAS de esa conversación (rapidfuzz).
Solo se guarda una captura si en pantalla está una frase de la conversación: así la imagen es seguro de esa escena.
  from capturas_video import buscar_en_video
"""
import asyncio, glob, json, os, re, shutil, subprocess, sys, tempfile
FFMPEG = r'D:\ffmpeg\bin\ffmpeg.exe'
TMP = os.path.join(r'C:\Mods\yakuza5\trabajo', 'videos_tmp')
PASO = 2


SIN_RED = {'si': False}   # (28-11) tras un bloqueo de YouTube: solo vídeos ya bajados; los demás se aparcan


class Aparcado(Exception):
    pass


def bajar(url, carpeta):
    os.makedirs(carpeta, exist_ok=True)
    sal = os.path.join(carpeta, 'v.%(ext)s')
    ya = [x for x in glob.glob(os.path.join(carpeta, 'v.*')) if not x.endswith('.part')]
    if not ya and os.path.exists(os.path.join(carpeta, 'ocr.json')) and os.path.exists(os.path.join(carpeta, 'fotogramas_listos')):
        return 'ya_leido'   # el vídeo se borró pero sus fotogramas y lo leído siguen
    if not ya and SIN_RED['si']: raise Aparcado(url)
    if not ya:
        # (28-11) YouTube bloquea si se bajan muchos seguidos («Sign in to confirm you're not a bot»): pausa entre
        # descargas y, si bloquea, esperar 15 min y reintentar (hasta 4 veces) en vez de dar el vídeo por malo
        import time
        for intento in range(5):
            base = [sys.executable, '-m', 'yt_dlp', '-q', '--no-warnings', '--sleep-requests', '2',
                    '-f', 'bv*[height<=480][ext=mp4]/bv*[height<=480]/b[height<=480]/b', '-o', sal, url]
            r = subprocess.run(base, check=False, timeout=1800, capture_output=True, text=True, encoding='utf-8', errors='replace')
            if 'not a bot' in (r.stderr or '') or 'Sign in to confirm' in (r.stderr or ''):
                # (28-11, con permiso del usuario) de respaldo: el modo «android» de yt-dlp
                r = subprocess.run(base[:3] + ['--extractor-args', 'youtube:player_client=android'] + base[3:], check=False,
                                   timeout=1800, capture_output=True, text=True, encoding='utf-8', errors='replace')
            if 'not a bot' in (r.stderr or '') or 'Sign in to confirm' in (r.stderr or ''):
                SIN_RED['si'] = True   # no esperar: seguir con lo ya bajado y aparcar este
                print('  YouTube bloquea: sigo con los vídeos ya bajados y aparco este', flush=True)
                raise Aparcado(url)
            break
        time.sleep(20)
    v = [x for x in glob.glob(os.path.join(carpeta, 'v.*')) if not x.endswith('.part')]
    return v[0] if v else None


def fotogramas(video, carpeta):
    fd = os.path.join(carpeta, 'f'); listo = os.path.join(carpeta, 'fotogramas_listos')
    if not os.path.exists(listo):   # (28-11) si ffmpeg se cortó, los fotogramas estarían a medias: se rehacen
        shutil.rmtree(fd, ignore_errors=True)
        try: os.remove(os.path.join(carpeta, 'ocr.json'))
        except OSError: pass
        os.makedirs(fd, exist_ok=True)
        r = subprocess.run([FFMPEG, '-loglevel', 'error', '-i', video, '-vf', f'fps=1/{PASO},scale=854:-2', '-q:v', '3',
                            os.path.join(fd, '%05d.jpg')], check=False, timeout=3600)
        if r.returncode == 0: open(listo, 'w').write('ok')
    return sorted(glob.glob(os.path.join(fd, '*.jpg')))


async def _ocr(rutas):
    from winrt.windows.media.ocr import OcrEngine
    from winrt.windows.globalization import Language
    from winrt.windows.storage import StorageFile, FileAccessMode
    from winrt.windows.graphics.imaging import BitmapDecoder
    eng = OcrEngine.try_create_from_language(Language('en-US'))
    out = []
    for r in rutas:
        try:
            f = await StorageFile.get_file_from_path_async(os.path.abspath(r))
            s = await f.open_async(FileAccessMode.READ)
            dec = await BitmapDecoder.create_async(s)
            bmp = await dec.get_software_bitmap_async()
            res = await eng.recognize_async(bmp)
            out.append(res.text or '')
        except Exception as e:
            out.append('')
    return out


def leer(rutas, cache_txt):
    if os.path.exists(cache_txt): return json.load(open(cache_txt, encoding='utf-8'))
    txt = asyncio.run(_ocr(rutas))
    json.dump(txt, open(cache_txt, 'w', encoding='utf-8'), ensure_ascii=False)
    return txt


def limpio(t):
    return re.sub(r'[^a-z0-9 ]+', ' ', re.sub(r'<[^>]+>', ' ', t or '').lower()).split()


def buscar_en_video(url, frases, max_capturas=5, umbral=80):
    """frases: lista de (clave, texto inglés). Devuelve [(ruta_fotograma, segundo, clave, parecido)] de los mejores."""
    from rapidfuzz import fuzz
    vid = re.search(r'v=([\w-]+)', url).group(1)
    carpeta = os.path.join(TMP, vid)
    v = bajar(url, carpeta)
    if not v: return None
    fr = sorted(glob.glob(os.path.join(carpeta, 'f', '*.jpg'))) if v == 'ya_leido' else fotogramas(v, carpeta)
    txt = leer(fr, os.path.join(carpeta, 'ocr.json'))
    mejores = {}
    for i, t in enumerate(txt):
        tl = ' '.join(limpio(t))
        if len(tl) < 12: continue
        for clave, en in frases:
            e = ' '.join(limpio(en))
            if len(e) < 12: continue
            p = fuzz.partial_ratio(e[:90], tl) if len(e) <= len(tl) else fuzz.partial_ratio(tl, e[:90])
            if p >= umbral and (clave not in mejores or p > mejores[clave][3]):
                mejores[clave] = (fr[i], i * PASO, clave, p, t)   # t = texto leído en pantalla (para ver si sale el nombre)
    return sorted(mejores.values(), key=lambda x: x[1])[:max_capturas]

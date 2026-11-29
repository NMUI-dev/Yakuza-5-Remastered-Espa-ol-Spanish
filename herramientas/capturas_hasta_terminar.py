# -*- coding: utf-8 -*-
r"""(claude1, 28-11-2026) El usuario eligió ESPERAR cuando YouTube bloquea («not a bot»). Repite capturas_glosario.py
(espera 30 min entre vueltas, máximo 12 = ~6 h). En cada vuelta, si el glosario del usuario está cerrado, pasa lo que
confirmó al glosario de claude1 con su foto (glosario --auto -> archivar_confirmados -> glosario) y ordena las carpetas
(en_espera.py: solo los que tienen su NOMBRE en pantalla en la carpeta de revisión; el resto en EN ESPERA).
(28-11, pedido del usuario: «me avisas cuando pueda seguir revisando») En cuanto haya algún personaje NUEVO con su
nombre en pantalla, el programa TERMINA (sin borrar nada) para que claude1 mire las fotos y avise al usuario; luego se
vuelve a lanzar. Solo al terminar TODO borra los vídeos bajados (deja el texto leído, ocr.json).
  python -X utf8 capturas_hasta_terminar.py   (log: trabajo/capturas_log.txt)
"""
import glob, json, os, re, shutil, subprocess, sys, time
H = os.path.dirname(os.path.abspath(__file__))
LOG = r'C:\Mods\yakuza5\trabajo\capturas_log.txt'
TMP = r'C:\Mods\yakuza5\trabajo\videos_tmp'
DEST = r'C:\Mods\yakuza5\CAPTURAS_GENERO_Y5'
LOCK = r'C:\Mods\yakuza5\.~lock.GLOSARIO_GENERO_Y5.xlsx#'
ENV = dict(os.environ, PYTHONIOENCODING='utf-8')


def correr(args):
    with open(LOG, 'a', encoding='utf-8') as f:
        return subprocess.run([sys.executable, '-X', 'utf8', '-u'] + args, stdout=f, stderr=subprocess.STDOUT, env=ENV).returncode


def listos():
    """Carpetas NNN de la carpeta de revisión (= personajes con su nombre en pantalla)."""
    return {d for d in os.listdir(DEST) if re.fullmatch(r'\d{3}', d)} if os.path.isdir(DEST) else set()


def log(t):
    with open(LOG, 'a', encoding='utf-8') as f: f.write(t + '\n')


antes = listos()
terminado = False
for vuelta in range(12):
    log(f'\n=== vuelta {vuelta + 1} ({time.strftime("%H:%M")}) ===')
    rc = correr([os.path.join(H, 'capturas_glosario.py')])
    if not os.path.exists(LOCK):
        correr([os.path.join(H, 'glosario_genero.py'), '--auto'])
        correr([os.path.join(H, 'archivar_confirmados.py')])
        correr([os.path.join(H, 'glosario_genero.py')])
    correr([os.path.join(H, 'en_espera.py')])
    nuevos = listos() - antes
    if nuevos:
        log('LISTO PARA REVISAR: nuevos con su nombre en pantalla: ' + ', '.join(sorted(nuevos)))
        sys.exit(0)   # claude1 recibe el aviso, mira las fotos y avisa al usuario; luego lo vuelve a lanzar
    cola = open(LOG, encoding='utf-8', errors='replace').read()[-3000:]
    if rc == 0 and 'fin:' in cola.split('=== vuelta')[-1]:
        terminado = True; break
    log('BLOQUEO o vídeos aparcados: espero 30 min')
    time.sleep(1800)
if terminado:
    correr([os.path.join(H, 'ordenar_capturas.py')])
    for d in glob.glob(os.path.join(TMP, '*')):   # borrar vídeos y fotogramas; queda ocr.json (lo leído)
        for v in glob.glob(os.path.join(d, 'v.*')): os.remove(v)
        shutil.rmtree(os.path.join(d, 'f'), ignore_errors=True)
        try: os.remove(os.path.join(d, 'fotogramas_listos'))
        except OSError: pass
    log('TODO TERMINADO ' + time.strftime('%d-%m %H:%M'))
else:
    log('SIN TERMINAR tras 12 vueltas (YouTube sigue bloqueando): no se borra nada ' + time.strftime('%d-%m %H:%M'))

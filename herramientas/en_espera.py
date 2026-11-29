# -*- coding: utf-8 -*-
r"""(claude1, 28-11-2026) Pedidos del usuario: «si no tiene foto o prueba no me la pongas en la carpeta, así no me confundo;
crea una carpeta que diga EN ESPERA» y «también mete en espera si no sale el nombre en la captura: una carpeta que diga
A FALTA DE NOMBRE, así sé que agarraste el vídeo e imagen correctos con el diálogo que me dices en inglés».
- CAPTURAS_GENERO_Y5\NNN : SOLO los que tienen al menos una captura con SU NOMBRE en pantalla.
- CAPTURAS_GENERO_Y5\EN ESPERA\A FALTA DE NOMBRE\NNN - Nombre : con capturas de su escena (la frase inglesa coincide) pero
  en ninguna sale su nombre; con sus imágenes y LEEME.txt (frase exacta, vídeo y minuto).
- CAPTURAS_GENERO_Y5\EN ESPERA\SIN FOTOS\NNN - Nombre : todavía sin capturas (carpeta vacía) + LISTA.txt con el motivo.
Se ejecuta tras cada vuelta de capturas (capturas_hasta_terminar.py) y se puede lanzar a mano.
  python -X utf8 en_espera.py
"""
import json, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glosario_genero as GG

DEST = r'C:\Mods\yakuza5\CAPTURAS_GENERO_Y5'
ESP = os.path.join(DEST, 'EN ESPERA')
SIN_NOMBRE = os.path.join(ESP, 'A FALTA DE NOMBRE')
SIN_FOTOS = os.path.join(ESP, 'SIN FOTOS')


def nombre_carpeta(nn, k):
    return f'{nn} - ' + re.sub(r'[^\w\- @]+', '_', k).replace(' @ ', ' en ')[:110]


def main():
    import openpyxl
    cap = json.load(open(os.path.join(GG.T, 'capturas.json'), encoding='utf-8'))
    num = json.load(open(os.path.join(GG.T, 'carpetas.json'), encoding='utf-8'))
    filas = [str(r[0]) for r in openpyxl.load_workbook(GG.XLSX, data_only=True)['Personajes'].iter_rows(min_row=2, values_only=True) if r[0]]
    filas = [k for k in filas if k != 'Player']
    con = {k for k in filas if cap.get(k, {}).get('n')}
    con_nombre = {k for k in con if any(x.get('nombre_visto') for x in cap[k].get('capturas', []))}
    sin_nombre = con - con_nombre
    nn = lambda k: '%03d' % num[k] if k in num else '---'
    os.makedirs(ESP, exist_ok=True)
    # A FALTA DE NOMBRE: se rehace con la carpeta NNN que acaba de dejar capturas_glosario.py (o la que ya estaba aquí)
    viejas = {d.split(' - ', 1)[0]: os.path.join(SIN_NOMBRE, d) for d in (os.listdir(SIN_NOMBRE) if os.path.isdir(SIN_NOMBRE) else [])}
    tmp = SIN_NOMBRE + '_nuevo'
    if os.path.isdir(tmp): shutil.rmtree(tmp)
    os.makedirs(tmp)
    for k in sorted(sin_nombre, key=nn):
        src = os.path.join(DEST, nn(k))
        if not os.path.isdir(src): src = viejas.get(nn(k))
        if src and os.path.isdir(src): shutil.copytree(src, os.path.join(tmp, nombre_carpeta(nn(k), k)))
    if os.path.isdir(SIN_NOMBRE): shutil.rmtree(SIN_NOMBRE)
    os.rename(tmp, SIN_NOMBRE)
    # en la carpeta principal solo los que muestran SU NOMBRE
    validas = {nn(k) for k in con_nombre}
    for d in os.listdir(DEST):
        p = os.path.join(DEST, d)
        if os.path.isdir(p) and re.fullmatch(r'\d{3}', d) and d not in validas: shutil.rmtree(p)
    # SIN FOTOS
    if os.path.isdir(SIN_FOTOS): shutil.rmtree(SIN_FOTOS)
    os.makedirs(SIN_FOTOS)
    for d in os.listdir(ESP):   # restos de la forma vieja (carpetas «NNN - Nombre» sueltas en EN ESPERA)
        if re.match(r'\d{3} - ', d): shutil.rmtree(os.path.join(ESP, d), ignore_errors=True)
    lin = ['EN ESPERA. Cuando salga una captura con su nombre en pantalla, pasa a su carpeta NNN (número fijo).', '',
           'A FALTA DE NOMBRE (tienen capturas de su escena; la frase en inglés coincide, pero no sale su nombre):']
    lin += [f'  {nn(k)}  {k}' for k in sorted(sin_nombre, key=nn)] or ['  (ninguno)']
    lin += ['', 'SIN FOTOS:']
    sin = [k for k in filas if k not in con]
    for k in sin:
        os.makedirs(os.path.join(SIN_FOTOS, nombre_carpeta(nn(k), k)), exist_ok=True)
        v = cap.get(k, {})
        motivo = ('le falta bajar el vídeo (YouTube bloquea; se reintenta solo)' if v.get('aparcado') or k not in cap
                  else 'no encontré su escena en los vídeos probados')
        lin.append(f'  {nn(k)}  {k}  ->  {motivo}')
    for f in ('LISTA.txt',):
        try: os.remove(os.path.join(ESP, f))
        except OSError: pass
    open(os.path.join(ESP, 'LISTA.txt'), 'w', encoding='utf-8').write('\n'.join(lin) + '\n')
    print(len(con_nombre), 'con su nombre en', DEST, '|', len(sin_nombre), 'A FALTA DE NOMBRE |', len(sin), 'SIN FOTOS')


if __name__ == '__main__':
    main()

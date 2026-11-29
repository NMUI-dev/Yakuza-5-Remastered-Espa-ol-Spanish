# -*- coding: utf-8 -*-
"""(claude1, 27-11-2026) Comprueba una versión nueva contra la anterior:
  1. qué archivos del mod cambiaron (solo deberían cambiar los que llevan los textos tocados);
  2. en auth/subtitle.par: los tiempos de TODAS las filas iguales al original, ningún subtítulo de más de 128 bytes
     (el juego corta ahí: «hace mucho t», 27-11) y qué frases cambiaron respecto a la versión anterior.
  python comprobar_v111.py <entrega anterior> <entrega nueva>
"""
import hashlib, os, re, subprocess, sys, tempfile, shutil

PARTOOL = r'C:\Mods\yakuza5\entrega_v110\Herramientas para traduccion\programas\ParTool\ParTool.exe'
LIMITE = 128


def md5(p): return hashlib.md5(open(p, 'rb').read()).hexdigest()


def filas(p):
    t = open(p, 'rb').read().decode('utf-16')
    out = []
    for m in re.finditer(r'(?:^|\r\n)(\d+)\t(\d+)\t("(?:[^"]|"")*"|[^\t]*)\t(.*?)(?=\r\n|$)', t, re.S):
        s = m.group(3)
        if s.startswith('"'): s = s[1:-1].replace('""', '"')
        out.append((m.group(1), m.group(2), s, m.group(4)))
    return out


def extraer(par, d):
    subprocess.run([PARTOOL, 'extract', par, d], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, check=True)


def main(viejo, nuevo):
    a, b = os.path.join(viejo, 'archivos', 'data'), os.path.join(nuevo, 'archivos', 'data')
    lista = sorted(os.path.relpath(os.path.join(dp, f), b) for dp, _, fs in os.walk(b) for f in fs)
    cambiados = [r for r in lista if not os.path.exists(os.path.join(a, r)) or md5(os.path.join(a, r)) != md5(os.path.join(b, r))]
    print('archivos del mod:', len(lista), '| cambiados:', cambiados)
    tmp = tempfile.mkdtemp(prefix='comp_v111_')
    try:
        for n, base in (('o', os.path.join(nuevo, 'respaldo_original')), ('v', a), ('n', b)):
            extraer(os.path.join(base, 'auth', 'subtitle.par'), os.path.join(tmp, n))
        malos_t = largos = 0; dif = []
        nombres = sorted(os.listdir(os.path.join(tmp, 'o')))
        assert nombres == sorted(os.listdir(os.path.join(tmp, 'n'))), 'faltan o sobran escenas'
        for f in nombres:
            o, v, n = (filas(os.path.join(tmp, k, f)) for k in 'ovn')
            assert len(o) == len(n), (f, 'filas', len(o), len(n))
            for x, y, z in zip(o, v, n):
                if (x[0], x[1], x[3]) != (z[0], z[1], z[3]): malos_t += 1
                if len(z[2].encode('utf-8')) > LIMITE: largos += 1; print('  LARGO', f, len(z[2].encode('utf-8')), z[2][:60])
                if y[2] != z[2]: dif.append((f, y[2], z[2]))
        print('subtítulos:', sum(len(filas(os.path.join(tmp, 'n', f))) for f in nombres), '| tiempos distintos del original:',
              malos_t, '| de más de', LIMITE, 'bytes:', largos)
        print('frases cambiadas respecto a la versión anterior:', len(dif))
        for f, y, z in dif: print('  ', f, '|', y.replace('\n', ' / '), '  ->  ', z.replace('\n', ' / '))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main(*sys.argv[1:3])

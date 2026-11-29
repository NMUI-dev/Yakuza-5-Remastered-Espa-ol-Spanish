# -*- coding: utf-8 -*-
r"""(claude1, 28-11-2026) Tras capturas_glosario.py: quita las carpetas SIN capturas buenas y escribe SIN_CAPTURAS.txt.
NO renumera: el usuario revisa por lotes mientras se sacan las demás, y el número de carpeta de cada personaje tiene que
quedarse fijo (pedido del usuario 28-11: «dámelo en lotes, así reviso mientras esperamos»).
  python -X utf8 ordenar_capturas.py
"""
import json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glosario_genero as GG
from capturas_glosario import DEST, SAL


def main():
    import openpyxl
    cap = json.load(open(SAL, encoding='utf-8'))
    ws = openpyxl.load_workbook(GG.XLSX, data_only=True)['Personajes']
    filas = [str(r[0]) for r in ws.iter_rows(min_row=2, values_only=True) if r[0]]
    sin = [k for k in filas if not cap.get(k, {}).get('n')]
    for k in sin:
        c = cap.get(k, {}).get('carpeta')
        if c and os.path.isdir(os.path.join(DEST, c)): shutil.rmtree(os.path.join(DEST, c))
    open(os.path.join(DEST, 'SIN_CAPTURAS.txt'), 'w', encoding='utf-8').write(
        'Personajes del glosario sin capturas buenas (no encontré su escena en los vídeos de YouTube):\n' + '\n'.join(sin) + '\n')
    print(len(filas) - len(sin), 'con capturas;', len(sin), 'sin capturas (carpetas vacías quitadas) ->', DEST)


if __name__ == '__main__':
    main()

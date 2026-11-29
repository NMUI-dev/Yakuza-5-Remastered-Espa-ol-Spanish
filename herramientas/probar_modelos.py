# -*- coding: utf-8 -*-
"""(claude1, 27-11-2026) Comprobación de modelo_por_conversacion.py con casos sabidos. Sale 1 si alguno falla.
  python -X utf8 herramientas/probar_modelos.py   (antes: python -X utf8 herramientas/modelo_por_conversacion.py)"""
import json, os, sys
D = json.load(open(r'C:\Mods\yakuza5\trabajo\genero_cine_2711\modelos_conversacion.json', encoding='utf-8'))
CASOS = [  # (conversación, modelo que TIENE que salir, modelo que NO puede salir)
    ('uid00340001', 'c_aw_cb02_kaguya', None),            # Kaguya, club de Sapporo
    ('uid0134000c', 'c_aw_cb02_kaguya', None),            # Saejima con Kaguya (por la cita a 00340001)
    ('uid0036005f', 'c_aw_cb01_riku', None),              # Riku
    ('uid00330377', 'c_cm_takasugi', None),               # Takasugi
    ('uid0116013a', 'c_cw_se02_daddy', 'c_ew_sou_sit_young_09'),   # Daddy Papa (el 0x400 de las coordenadas no cuenta)
    ('uid01020bd9', 'c_cm_mt_yoko', 'c_ew_sou_sit_young_09'),      # Yoko (modelo de hombre: okama)
    ('uid010c076e', None, 'c_ew_nag_sit_young_02'),       # la cita falsa 00180000 de la cabecera no cuenta
]
mal = 0
for uid, si, no in CASOS:
    ms = D.get(uid, {}).get('modelos', [])
    ok = (si is None or si in ms) and (no is None or no not in ms)
    mal += not ok
    print('OK ' if ok else 'MAL', uid, ms[:6])
print(len(CASOS) - mal, '/', len(CASOS), 'bien')
sys.exit(1 if mal else 0)

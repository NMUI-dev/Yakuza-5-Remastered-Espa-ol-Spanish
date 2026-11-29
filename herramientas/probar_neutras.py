# -*- coding: utf-8 -*-
"""(claude1, 27-11-2026) Comprobación de glosario_genero.neutra(): qué frases se escriben igual para hombre y mujer.
Casos reales del Yakuza 5 que fallaron o pueden fallar. Uso: python -X utf8 herramientas/probar_neutras.py (sale 1 si falla alguno)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glosario_genero as g

CASOS = [  # (forma detectada, frase en español, ¿neutra?)
    ('soy solo', 'Ahora soy solo una okama normal con mucho maquillaje.', True),      # solo = solamente
    ('Soy solo', 'Soy solo otro miembro del equipo.', True),
    ('estoy solo', 'No estoy solo en esto. Me siento un poco mejor.', False),         # solo = sin nadie -> «sola»
    ('tú: estás justo', 'O sea, estás justo ahí, así que queda perfecto.', True),
    ('tú: Estás bajo', '¿Estás bajo mucha presión?', True),
    ('me pongo manos', 'Mejor me pongo manos a la obra.)', True),
    ('tú: eres hipócrita', 'Eso es lo que eres hipócrita.', True),
    ('tú: Te quedas adentro', '¿Te quedas adentro, acurrucado sobre tu futón?', False),  # «acurrucada» si es mujer
    ('estoy seguro', 'No estoy seguro de que fuera eso.', False),
    ('estoy\r\nquebrado', 'no cambiará el hecho de que estoy\r\nquebrado.', False),
]
mal = 0
for f, es, quiero in CASOS:
    r = g.neutra(f, es)
    if r != quiero: mal += 1
    print('OK ' if r == quiero else 'MAL', repr(f), '->', r)
print(len(CASOS) - mal, '/', len(CASOS), 'bien')
sys.exit(1 if mal else 0)

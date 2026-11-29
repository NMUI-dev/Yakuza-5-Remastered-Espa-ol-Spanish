# Yakuza 5 - cómo se aplicaron los diálogos (29-11-2026, claude1)
- herramientas/aplicar_arreglos_csv.py arreglos_dialogos.json: toca solo la celda «espanol» de las 131 filas (copia: trabajo/textos.csv.antes_arreglos_dialogos); 131 bien, 0 filas ajenas cambiadas.
- herramienta_traduccion.py aplicar (log: yakuza5/trabajo/aplicar_dialogos_2911.log) y salida/data copiada a entrega_en_curso/archivos/data.
- comprobar_v111.py contra la copia de antes (yakuza5/trabajo/en_curso_antes_dialogos_2911): cambian solo subtitle.par, boot_en.par, mail.bin, common.par y wdr.par (donde están las 131 filas); tiempos de subtítulos iguales al original; 0 de más de 128 bytes; la única frase de escena cambiada es la 2464 (buscada).
- Renglones: ninguno de los corregidos pasa de 165 letras (el 99 % de las conversaciones que ya se ven bien).
- SIN instalar en Steam y SIN numerar la versión.


## Anchos (16) y nombres (5), 29-11 (claude1)
- aplicar_arreglos_csv.py arreglos_cortes.json y arreglos_nombres.json (los 3 «escena:» ya estaban en nombres_por_escena.json). 2095/68472 (Princess League) en FEMENINO «a la afortunada ganadora» (copia: arreglos_cortes.json.antes_ganadora_2911).
- Rearmado (log trabajo/aplicar_cortes_2911.log); comprobar_v111.py contra trabajo/en_curso_antes_cortes_2911: cambian solo subtitle.par y wdr.par; tiempos 0 distintos; 0 de más de 128 bytes; 13 escenas cambiadas (las 16 filas).
- Watase (imágenes): sacada de boot_en.par y auth_telop_en.par: las dos distintas de la inglesa e iguales entre sí.
- SIN instalar en Steam (allí sigue la entrega_en_curso con solo las 13 de escenas).

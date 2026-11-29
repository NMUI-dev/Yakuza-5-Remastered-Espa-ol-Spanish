# Yakuza 5 v1.0.11 (29-11-2026): género según quién habla de verdad

Avisos de Facebook y Steam: un subtítulo cortado («hace mucho t») y frases con el sexo equivocado.

- **Subtítulo cortado:** el juego solo enseña 128 bytes de cada subtítulo de escena (tildes y ñ cuentan doble).
  `comprobar_v111.py` mira los 4.785: solo se pasaba uno.
- **Quién habla:** cada frase de un `.msg` lleva la función tipo 2 / sub 7 y en sus bytes 8-9 el número del nombre de
  quien habla en la tabla de nombres del archivo. Con eso, `genero_dialogos.py` compara cada palabra con género
  («estoy seguro/segura») con el sexo de quien habla o de quien escucha (modelo 3D de la escena, animación F_/M_ de la
  frase, japonés, glosario confirmado por el usuario con fotos).
- **Arreglos (219):** 13 en escenas, 131 en diálogos, 5 nombres (por escena: «Bailarín»/«Bailarina»), 16 subtítulos
  partidos en dos renglones, 2 imágenes (Watase), 45 neutros y 7 sueltos.
- **Regla del usuario (29-11):** si el juego no dice el sexo de un personaje, la frase va en NEUTRO («Estoy seguro» ->
  «No tengo duda»); el género solo donde el juego lo dice. `neutras_pendientes.py` saca esas frases.
- **Cómo se meten:** `aplicar_arreglos_csv.py <json>` cambia solo la celda «espanol» de cada fila del textos.csv (y se
  niega si el texto esperado no está una sola vez). Luego `herramienta_traduccion.py aplicar`.
- **Datos de la herramienta:** `datos_v1011.py` pone el español corregido en datos/traducciones.json y, SOLO en los
  textos corregidos, en el «es» de datos/textos_extra.json (que guarda lo que el paquete pone en cada sitio).
  Prueba: con las herramientas limpias (sin trabajo/), «extraer» da la misma hoja (71.861 filas, 0 distintas) y
  «aplicar» los mismos 32 archivos (contenido idéntico; dos .par solo cambian las fechas de su cabecera).
- **Nombres por escena:** datos/nombres_por_escena.json (los de trabajo/ mandan sobre ellos).

Archivos: `arreglos_*.json` (id del textos.csv: [texto que debe estar, texto nuevo, quién y por qué]).

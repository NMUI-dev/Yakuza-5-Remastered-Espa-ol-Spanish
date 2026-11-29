# Yakuza 5 - frases en neutro para los personajes sin confirmar (29-11-2026, claude1)

Pedido del usuario: «poner diálogos neutrales a los PJ que faltan» y «la diferencia de género la dejamos en los momentos que
no se pueda, así reducimos la lista».

Los 120 sin confirmar de GLOSARIO_GENERO_Y5.xlsx:
- 12 sin ninguna frase con género: no hace falta nada.
- 48 con todas sus frases marcadas por el INGLÉS (ma'am, sir, Woman...): se sigue el original. Revisadas las 88 frases:
  72 coinciden con el español; 16 mirados a mano: 14 bien, 2 pasados a neutro (19457, 26235: se dicen a otra persona).
- 53 + 7 (mixtos) con frases que se pueden poner en neutro: herramientas/neutras_pendientes.py ->
  neutras_pendientes.json (68 filas). Un ayudante escribió arreglos_neutras.json: 45 en neutro y 23 «_dejadas» (en todas
  el juego ya dice el sexo: quien escucha es Kiryu, Saejima, Shinada, Akiyama o Haruka, o lo dice el inglés; motivo en cada una).
- arreglos_extra_2911.json (7): 60165 Haruka «grosera»; 44018/44019 Brave Girl «niña» («Is that her dog?»); 58946 Masuda,
  25295, 40917 Nakamura, 19457, 26235 en neutro.
- Resultado: NINGUNO de los 120 necesita ya que el usuario confirme su sexo para el texto (las frases o son neutras o siguen
  lo que dice el juego). El glosario del usuario no se ha tocado.

Aplicado con herramientas/aplicar_arreglos_csv.py (copias textos.csv.antes_arreglos_neutras y .antes_arreglos_extra_2911),
rearmado (trabajo/aplicar_neutras_2911.log) y comparado con trabajo/en_curso_antes_neutras_2911 (comprobar_v111.py).
SIN instalar en Steam y SIN numerar.
- Comparado: cambian wdr.par (textos) y subtitle.par solo en la cabecera (fechas del rearmado; los 205 archivos de dentro idénticos); tiempos iguales; 0 de más de 128 bytes. Copia de antes: trabajo/en_curso_antes_neutras_2911.

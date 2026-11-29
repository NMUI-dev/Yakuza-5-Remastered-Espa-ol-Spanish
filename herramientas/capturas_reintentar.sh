#!/bin/bash
# (claude1, 29-11-2026) the user: "retoma lo del yakuza de fondo para poder verlo". YouTube blocks downloads ("not a bot"):
# capturas_glosario.py parks those characters. This runs it again every hour (8 times at most) until none is parked.
# Each run: trabajo/genero_cine_2711/capturas_2911_<n>.log ; summary line "fin: X con capturas de Y | aparcados Z".
cd "$(dirname "$0")"
for n in 1 2 3 4 5 6 7 8; do
  L=../trabajo/genero_cine_2711/capturas_2911_$n.log
  python -X utf8 capturas_glosario.py > $L 2>&1
  r=$(grep -a "^fin:" $L | tail -1); echo "$(date +%H:%M) pasada $n: ${r:-sin resumen}" >> ../trabajo/genero_cine_2711/capturas_reintentos.txt
  echo "$r" | grep -q "aparcados 0" && break
  sleep 3600
done

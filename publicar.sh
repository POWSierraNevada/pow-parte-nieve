#!/bin/bash
# Guarda la imagen recién pintada en el repositorio y avisa a la rutina de Claude que la publica con Metricool.
# Uso: bash publicar.sh 2026-12-20.jpg      (el archivo está en historias/)
set -e
img="$1"
git config user.name "POW parte de nieve"
git config user.email "actions@users.noreply.github.com"
git add historias
git commit -q -m "Parte de nieve $(date +%F) · $img" || echo "Sin cambios"
git push -q
url="https://raw.githubusercontent.com/${GITHUB_REPOSITORY}/$(git rev-parse HEAD)/historias/$img"
for i in 1 2 3 4 5 6; do curl -sfI "$url" > /dev/null && break; sleep 5; done
echo "Imagen: $url"
if [ "$PUBLICAR" != "true" ]; then echo "Es una prueba: no se publica."; exit 0; fi
if [ -z "$RUTINA_TOKEN" ] || [ -z "$RUTINA_ID" ]; then echo "Falta la llave de la rutina de Claude: la imagen está hecha, pero no se publica."; exit 0; fi
estado=$(python3 -c "import json,sys; print(json.load(open('historias/$(date +%F).lista.json'))['estado'])")
texto="PARTE DE NIEVE DE POW. FECHA=$(date +%F) ESTADO=$estado IMAGEN=$url"
cuerpo=$(python3 -c "import json,sys; print(json.dumps({'text': sys.argv[1]}))" "$texto")
for i in 1 2 3; do
  codigo=$(curl -sS -o /tmp/rutina.json -w "%{http_code}" -X POST "https://api.anthropic.com/v1/claude_code/routines/${RUTINA_ID}/fire" \
    -H "Authorization: Bearer ${RUTINA_TOKEN}" -H "anthropic-version: 2023-06-01" \
    -H "anthropic-beta: experimental-cc-routine-2026-04-01" -H "content-type: application/json" -d "$cuerpo") || codigo=000
  if [ "$codigo" = "200" ]; then echo "Rutina avisada."; exit 0; fi
  echo "La rutina ha contestado $codigo; reintento."; sleep 20
done
echo "No he podido avisar a la rutina."; cat /tmp/rutina.json 2>/dev/null | head -c 400; exit 1

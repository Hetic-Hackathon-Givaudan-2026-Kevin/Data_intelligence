#!/usr/bin/env bash
# Mission 2 (Amir) : tous les tests en une seule commande, depuis Git Bash.
#   bash ~/Projects/Data_intelligence/docs/m2_amir/tout_lancer.sh
# 1. Vérifie la branche, Ollama et le modèle.
# 2. Agent d'origine (port 8100 ou suivant) : 16 tests « avant ».
# 3. Remplace ia/main.py par docs/m2_amir/amelioration/main.py, puis pytest (non-régression).
# 4. Agent amélioré (port 8150 ou suivant) : 5 tests « apres » et 2 tests x 3 « variabilite ».
# 5. git add des fichiers par leur nom, commit et push sur data/amir-m2.
# Ports différents (8100+ puis 8150+) : les tests « apres » ne peuvent pas tomber sur l'ancien agent.
# Relançable : une étape déjà faite (fichier de résultats présent) est sautée.

set -u
export PYTHONUTF8=1 PYTHONIOENCODING=utf-8

cd "$(dirname "${BASH_SOURCE[0]}")/../.." || exit 1
RACINE=$(pwd)
PY="$RACINE/ia/.venv/Scripts/python"
[ -f "$PY.exe" ] || [ -f "$PY" ] || PY="$RACINE/ia/.venv/bin/python"
TESTS="docs/m2_amir/lancer_tests.py"
RES="docs/m2_amir/resultats"
TMPD=$(mktemp -d)
API_PID=""
PORT=""
AMELIORATION=non

arreter_api() {
    [ -n "$API_PID" ] || return 0
    local winpid
    winpid=$(cat "/proc/$API_PID/winpid" 2>/dev/null)
    if [ -n "$winpid" ] && command -v taskkill >/dev/null 2>&1; then
        taskkill //F //T //PID "$winpid" >/dev/null 2>&1
    fi
    kill "$API_PID" 2>/dev/null
    API_PID=""
    sleep 1
}

stop() {
    echo
    echo "STOP : $1"
    echo "Envoie une capture de cet écran à Claude."
    arreter_api
    exit 1
}

trap arreter_api EXIT
trap 'echo; echo "Interrompu."; exit 130' INT

api_repond() {  # un serveur répond sur ce port (route rapide, sans appel à Ollama)
    curl -s -o /dev/null -m 5 "http://127.0.0.1:$1/openapi.json"
}

demarrer_api() {
    # Premier port libre à partir de $1 : jamais un ancien agent resté allumé.
    PORT=$1
    while api_repond "$PORT"; do
        PORT=$((PORT + 1))
        [ "$PORT" -lt $(($1 + 20)) ] || stop "aucun port libre entre $1 et $PORT."
    done
    LOG="$TMPD/api_$PORT.log"
    "$PY" -m uvicorn main:app --app-dir ia --env-file ia/.env --host 127.0.0.1 --port "$PORT" > "$LOG" 2>&1 &
    API_PID=$!
    # Prêt quand uvicorn l'écrit dans son journal (/health peut prendre plus de 2 s sous Windows).
    for _ in $(seq 1 120); do
        grep -q "Uvicorn running on" "$LOG" 2>/dev/null && return 0
        grep -qE "ERROR|Traceback|Errno" "$LOG" 2>/dev/null && break
        sleep 1
    done
    cat "$LOG"
    stop "l'agent ne démarre pas (port $PORT)."
}

deja_fait() { ls "$RES"/"$1"_*.json >/dev/null 2>&1; }

echo "Mission 2 : tout se fait seul (20 à 40 min). Ne ferme pas ce terminal."
echo
echo "== 1/5 Vérifications"
BRANCHE=$(git rev-parse --abbrev-ref HEAD 2>/dev/null)
[ "$BRANCHE" = "data/amir-m2" ] || stop "tu es sur la branche « $BRANCHE » au lieu de data/amir-m2."
[ -f "$PY.exe" ] || [ -f "$PY" ] || stop "Python du projet introuvable (ia/.venv)."
[ -f ia/.env ] || stop "le fichier ia/.env est introuvable."
MODELE=$(sed -n 's/^[[:space:]]*MODEL[[:space:]]*=//p' ia/.env | tr -d '\r"'"'"' ' | head -n 1)
[ -n "$MODELE" ] || MODELE="qwen2.5:1.5b"
command -v ollama >/dev/null 2>&1 || stop "la commande ollama est introuvable (Ollama n'est pas installé ?)."
if ! ollama list > "$TMPD/ollama.txt" 2>&1; then
    echo "Démarrage d'Ollama..."
    ollama serve > "$TMPD/ollama_serve.log" 2>&1 &
    sleep 8
    ollama list > "$TMPD/ollama.txt" 2>&1 || stop "Ollama ne démarre pas."
fi
if ! grep -q "^$MODELE" "$TMPD/ollama.txt"; then
    echo "Téléchargement du modèle $MODELE (environ 1 Go)..."
    ollama pull "$MODELE" || stop "le téléchargement du modèle a échoué."
fi
# Sous Windows, « localhost » essaie d'abord IPv6 (::1) et perd environ 2 s à chaque appel à Ollama.
# Même serveur Ollama, adresse IPv4 directe (une variable d'environnement passe avant ia/.env).
OLLAMA_ENV=$(sed -n 's/^[[:space:]]*OLLAMA_URL[[:space:]]*=//p' ia/.env | tr -d '\r"'"'"' ' | head -n 1)
[ -n "$OLLAMA_ENV" ] && export OLLAMA_URL="${OLLAMA_ENV/localhost/127.0.0.1}"
echo "OK : branche data/amir-m2, Ollama et $MODELE prêts."

echo
echo "== 2/5 Agent d'origine : 16 tests « avant » (5 à 15 min)"
if deja_fait avant; then
    echo "Déjà fait, je passe."
else
    grep -q "CADRE_ANSWER" ia/main.py && stop "ia/main.py contient déjà l'amélioration : les tests « avant » seraient faux."
    demarrer_api 8100
    API_URL=http://127.0.0.1:$PORT "$PY" "$TESTS" --etiquette avant || stop "les tests « avant » se sont arrêtés."
    arreter_api
fi

echo
echo "== 3/5 Amélioration de l'agent + tests automatiques (pytest)"
mkdir -p "$RES"
if ! grep -q "CADRE_ANSWER" ia/main.py; then
    git diff --quiet HEAD -- ia/main.py || stop "ia/main.py a été modifié à la main : je n'y touche pas."
    cp docs/m2_amir/amelioration/main.py ia/main.py
fi
( cd ia && "$PY" -m pytest -q -p no:cacheprovider ) 2>&1 | tee "$RES/pytest_apres_amelioration.txt"
if [ "${PIPESTATUS[0]}" -eq 0 ]; then
    AMELIORATION=oui
    echo "OK : l'agent amélioré passe tous les tests automatiques."
else
    echo "pytest échoue : je remets ia/main.py d'origine, sans l'amélioration."
    git checkout -- ia/main.py
fi

echo
echo "== 4/5 Tests « apres » et « variabilite » (5 à 15 min)"
if deja_fait apres && deja_fait variabilite; then
    echo "Déjà fait, je passe."
else
    demarrer_api 8150
    if [ "$AMELIORATION" = oui ] && ! deja_fait apres; then
        API_URL=http://127.0.0.1:$PORT "$PY" "$TESTS" --etiquette apres --ids I2 H1 P3 A2 I1 || stop "les tests « apres » se sont arrêtés."
    fi
    if ! deja_fait variabilite; then
        API_URL=http://127.0.0.1:$PORT "$PY" "$TESTS" --etiquette variabilite --ids H1 P3 --repetitions 3 || stop "les tests « variabilite » se sont arrêtés."
    fi
    arreter_api
fi

echo
echo "== 5/5 Enregistrement sur GitHub (branche data/amir-m2)"
git add "$RES" docs/m2_amir/tout_lancer.sh docs/m2_amir/amelioration/main.py || stop "git add a échoué."
if [ "$AMELIORATION" = oui ]; then
    git add ia/main.py || stop "git add ia/main.py a échoué."
fi
if git diff --cached --quiet; then
    echo "Rien de nouveau à enregistrer."
else
    git commit -q -m "M2 Amir : traces avant/après amélioration et variabilité" \
        -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0155jQs7Nu7evsMuqTnQURmW" || stop "le commit a échoué."
    git log --oneline -1
fi
git push -q || stop "l'envoi sur GitHub a échoué (tout est bien enregistré sur ton PC)."

echo
echo "FIN : tout est fait et envoyé sur GitHub. Amélioration gardée : $AMELIORATION."
echo "Écris « fini » à Claude."

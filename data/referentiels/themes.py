"""Table thèmes ↔ secteurs : de quoi parle un texte, et quels clients sont concernés.

Usage, depuis la racine du repo :
    python data/referentiels/themes.py                 # résumé : thème → clients
    python data/referentiels/themes.py "texte à lire"  # thèmes reconnus dans le texte, et clients

Lit data/referentiels/themes_secteurs.json et ia/donnees/clients.json. N'écrit rien.
Sert à relier un signal sans client (marché, article, tendance) aux clients de la base.
"""

import json
import sys
import unicodedata
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
TABLE = json.loads((RACINE / "data" / "referentiels" / "themes_secteurs.json").read_text(encoding="utf-8"))
THEMES = TABLE["themes"]
CLIENTS = json.loads((RACINE / "ia" / "donnees" / "clients.json").read_text(encoding="utf-8"))


def simplifier(texte):
    """Minuscules, sans accents, espaces simples : « Boisson Énergisante » → « boisson energisante »."""
    sans_accents = unicodedata.normalize("NFKD", texte).encode("ascii", "ignore").decode("ascii")
    return " ".join(sans_accents.lower().split())


def themes_du_texte(texte):
    """Thèmes dont au moins un mot-clé apparaît dans le texte, dans l'ordre de la table."""
    t = simplifier(texte)
    return [code for code, theme in THEMES.items() if any(simplifier(m) in t for m in theme["mots_cles"])]


def clients_du_theme(code):
    """Ids des clients (ia/donnees/clients.json) dont le secteur fait partie du thème."""
    secteurs = set(THEMES[code]["secteurs"])
    return [c["id"] for c in CLIENTS if c["sector"] in secteurs]


def clients_du_texte(texte):
    """{thème: [ids clients]} pour un texte (article, titre, description de signal)."""
    return {code: clients_du_theme(code) for code in themes_du_texte(texte)}


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(json.dumps(clients_du_texte(" ".join(sys.argv[1:])), ensure_ascii=False, indent=2))
    else:
        noms = {c["id"]: c["name"] for c in CLIENTS}
        for code, theme in THEMES.items():
            ids = clients_du_theme(code)
            print(f"{theme['libelle']} (signaux : {len(theme['signaux'])}) → {len(ids)} clients : "
                  + ", ".join(f"{i} {noms[i]}" for i in ids))

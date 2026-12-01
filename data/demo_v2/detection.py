"""Détection des opportunités (DATA-US07) : applique data/demo_v2/regles_detection.json aux signaux
et aux projets de chaque client.

    from detection import charger_regles, detecter
    opportunites, signaux = detecter(clients, projets, signaux_bruts, charger_regles())

Entrée : signaux bruts, avec `client_id` (null pour un signal de marché) et `category` (catégorie
d'opportunité d'un signal de marché, null pour un signal client), sans `opportunity_id`.
Sortie : les opportunités détectées (id, client_id, title, category, status, rule_id, justification,
signal_ids) et une copie des signaux dont `opportunity_id` est rempli (None si non rattaché).
Les règles communes sont écrites en clair dans regles_detection.json.
"""

import json
import re
import unicodedata
from pathlib import Path

FICHIER_REGLES = Path(__file__).resolve().parent / "regles_detection.json"


def charger_regles(chemin=FICHIER_REGLES):
    return json.loads(Path(chemin).read_text(encoding="utf-8"))["regles"]


def normaliser(texte):
    """Minuscules, sans accents, apostrophes unifiées : la recherche de mots-clés y est insensible."""
    texte = unicodedata.normalize("NFKD", texte.replace("’", "'")).encode("ascii", "ignore").decode()
    return texte.lower()


def contient(texte, mot):
    return normaliser(mot) in normaliser(texte)


# Négation : un mot-clé précédé ou suivi de près par l'un de ces mots, dans la même proposition,
# ne compte pas (« pas de contrainte budgétaire », « le budget n'est pas un frein »).
# « sans » n'en fait pas partie : « sans benzoate » est une demande de reformulation.
NEGATIONS = {"pas", "aucun", "aucune", "jamais", "ni", "nullement"}
FENETRE_NEGATION = 4
_PROPOSITION = re.compile(r"[.;:!?,]| mais ")


def _motif(mot):
    """« budget* » : mot entier ou début de mot ; « coût » : mot entier ; « a|b » : l'un ou l'autre."""
    parties = []
    for m in normaliser(mot).split("|"):
        m = m.strip()
        prefixe = m.endswith("*")
        corps = r"\s+".join(re.escape(x) for x in m.rstrip("*").split())
        parties.append(rf"(?<![a-z0-9]){corps}" + ("" if prefixe else r"(?![a-z0-9])"))
    return re.compile("|".join(parties))


def _nie(proposition, debut, fin):
    avant = re.findall(r"[a-z]+", proposition[:debut])[-FENETRE_NEGATION:]
    apres = re.findall(r"[a-z]+", proposition[fin:])[:FENETRE_NEGATION]
    return bool(NEGATIONS & set(avant + apres))


def mentionne(texte, mot_cle):
    """Le texte contient-il le mot-clé, hors négation ?

    mot_cle : « mot », « début* », « a|b », ou une liste dont chaque élément doit être présent dans la
    même proposition (« réduire* » + « sucre|sel ») : la liste exprime une association de mots.
    """
    groupes = mot_cle if isinstance(mot_cle, list) else [mot_cle]
    for proposition in _PROPOSITION.split(normaliser(texte)):
        if all(any(not _nie(proposition, m.start(), m.end()) for m in _motif(g).finditer(proposition))
               for g in groupes):
            return True
    return False


def projet_cite(signal, projets):
    """Le projet cité par source_ref (« data/demo_v2/projects.json#P-01 »), ou None."""
    ref = signal.get("source_ref") or ""
    if "projects.json#" not in ref:
        return None
    pid = ref.split("projects.json#")[1].split()[0]
    return next((p for p in projets if p["id"] == pid), None)


def declenche(regle, signal, projets):
    """Le signal remplit-il la condition de la règle (type, mot-clé, statut du projet cité) ?"""
    condition = regle["condition"]
    if signal["source_type"] not in condition["types_de_signaux"]:
        return False
    if not any(mentionne(signal["description"], m) for m in condition["mots_cles"]):
        return False
    if any(mentionne(signal["description"], m) for m in condition.get("sauf_si", [])):
        return False
    if condition["statut_du_projet_cite"]:
        projet = projet_cite(signal, projets)
        if projet is None or projet["status"] != condition["statut_du_projet_cite"]:
            return False
    return True


def trouver_theme(regle, signaux):
    """Premier thème de la règle mentionné par un des signaux : (mot-clé, texte du titre) ou None."""
    for theme in regle["opportunite"]["themes"]:
        if any(contient(s["description"], theme["si_le_signal_contient"]) for s in signaux):
            return theme["si_le_signal_contient"], theme["dans_le_titre"]
    return None


# Mots trop généraux pour dire que deux textes parlent du même produit.
MOTS_GENERAUX = {"client", "clients", "projet", "projets", "demande", "nouvelle", "nouveau", "nouvelles",
                 "formulation", "reformulation", "gamme", "arome", "aromes", "parfum", "parfums", "produit",
                 "produits", "pour", "dans", "avec", "sans", "plus", "moins", "son", "ses", "leur", "leurs",
                 "cette", "entre", "apres", "avant", "version", "travail", "sur", "les", "des", "une", "est"}


def _mots_objet(texte):
    return {m for m in re.findall(r"[a-z]+", normaliser(texte)) if len(m) >= 4 and m not in MOTS_GENERAUX}


def deja_engage(regle, theme, projets_client, declencheurs=()):
    """Un projet actif du client fait-il déjà ce que propose l'opportunité ?

    Sans thème reconnu, « {theme} » devient : un projet actif fait le même travail (il contient lui-même
    un mot-clé de la règle) sur le même produit que le signal (au moins un mot en commun hors mots
    généraux, ex. « nouvelle formulation du tonic »).
    """
    actifs = [p for p in projets_client if p["status"] == "active"]
    if theme is None and "{theme}" in regle["deja_engage_si_un_projet_actif_contient"]:
        objets = set().union(*(_mots_objet(s["description"]) for s in declencheurs)) if declencheurs else set()
        for p in actifs:
            texte = f"{p['name']} {p['description']}"
            meme_travail = any(mentionne(texte, m) for m in regle["condition"]["mots_cles"])
            if meme_travail and objets & _mots_objet(texte):
                return True
    mots = []
    for mot in regle["deja_engage_si_un_projet_actif_contient"]:
        if "{theme}" in mot:
            if theme is None:
                continue
            mot = mot.replace("{theme}", theme[0])
        mots.append(mot)
    return any(contient(f"{p['name']} {p['description']}", m) for p in actifs for m in mots)


def detecter(clients, projets, signaux, regles):
    """Renvoie (opportunités détectées, signaux avec opportunity_id rempli)."""
    opportunites, rattachement, pris = [], {}, set()
    for client in clients:
        propres = [s for s in signaux if s.get("client_id") == client["id"]]
        projets_client = [p for p in projets if p["client_id"] == client["id"]]
        for regle in regles:
            condition = regle["condition"]
            if condition["secteurs_client"] and client["sector"] not in condition["secteurs_client"]:
                continue
            # un signal sert une fois par famille : un besoin produit (R-01 à R-04, R-06) et une contrainte
            # de budget (R-05) peuvent venir du même signal ; deux besoins produit, non (ordre R-01, R-02…)
            famille = regle.get("famille", "besoin")
            declencheurs = [s for s in propres if (s["id"], famille) not in pris and declenche(regle, s, projets)]
            if len(declencheurs) < condition["nombre_min_signaux"]:
                continue
            if all(s["evidence_type"] == "hypothesis" for s in declencheurs):
                continue  # une hypothèse seule ne suffit pas
            theme = trouver_theme(regle, declencheurs)
            if deja_engage(regle, theme, projets_client, declencheurs):
                continue
            sortie = regle["opportunite"]
            libelle = theme[1] if theme else sortie["theme_par_defaut"]
            opp = {
                "id": f"O-{len(opportunites) + 1:02d}",
                "client_id": client["id"],
                "title": sortie["titre_type"].replace("{theme}", libelle or ""),
                "category": sortie["categorie"],
                "status": regle["statut_initial"],
                "rule_id": regle["id"],
                "justification": regle["justification_type"],
                "theme": theme[0] if theme else None,
                "signal_ids": [s["id"] for s in declencheurs],
            }
            for s in declencheurs:
                pris.add((s["id"], famille))
                rattachement.setdefault(s["id"], opp["id"])  # opportunity_id : la première opportunité
            opportunites.append(opp)

    for s in signaux:
        if s.get("client_id") is not None:
            continue
        cibles = [o for o in opportunites if o["category"] == s.get("category")
                  and (o["theme"] is None or contient(s["description"], o["theme"]))]
        if len(cibles) == 1:  # ambigu (plusieurs cibles) : non rattaché plutôt qu'un lien au hasard
            rattachement[s["id"]] = cibles[0]["id"]
            cibles[0]["signal_ids"].append(s["id"])

    signaux_sortie = [{**s, "opportunity_id": rattachement.get(s["id"])} for s in signaux]
    return opportunites, signaux_sortie

"""Jeu de CONTRÔLE de la détection des opportunités : 12 clients fictifs, 4 spécialités.

Usage, depuis la racine du repo :
    python data/eval_detection/generer_controle.py

Pourquoi un 2e jeu : les règles ont été améliorées en regardant les erreurs du jeu principal
(generer_jeu.py). Un score qui monte sur ce jeu-là peut venir de mots ajoutés « sur mesure ».
Ce jeu-ci a été écrit et figé AVANT de modifier les règles, avec d'autres formulations, et n'a
jamais servi à les régler : c'est lui qui dit si la détection progresse vraiment.

Écrit controle/clients.json, projects.json, signals.json et attendu.json (même format que le
jeu principal). Tout est fictif.
"""

import importlib.util
import json
from pathlib import Path

DOSSIER = Path(__file__).resolve().parent
SORTIE = DOSSIER / "controle"

_spec = importlib.util.spec_from_file_location("generer_jeu", DOSSIER / "generer_jeu.py")
gen = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gen)

# Même structure que generer_jeu.C :
# (id, nom, spécialité, pays, projets, signaux, attendu, pièges)
C = [
    # --- Boissons ----------------------------------------------------------------------------
    ("EC-01", "Vallon Sirops", "Boissons", "France",
     [("PC-0101", "completed", "Sirop fraise", "Arôme fraise d'un sirop à diluer, livré en mai 2026.")],
     [("SC-0101", "meeting_report", "fact", "Lors du rendez-vous du 12/11/2026, l'acheteur a annoncé le développement d'une famille de sirops à diluer pour 2027.", None, None),
      ("SC-0102", "project_history", "fact", "Après la livraison du projet PC-0101, le client signale que l'arôme fraise perd en intensité au bout de deux mois.", "PC-0101", None)],
     [("Nouvelle gamme", "to_qualify", ["SC-0101"], "paraphrase"),
      ("Amélioration produit", "detected", ["SC-0102"], "paraphrase")], []),
    ("EC-02", "Mistral Tea", "Boissons", "Italie", [],
     [("SC-0201", "client_request", "fact", "Le client souhaite diminuer de 30 % la teneur en sucre de sa boisson au thé.", None, None),
      ("SC-0202", "meeting_report", "fact", "Le client a précisé qu'il ne cherche pas de nouvelle gamme cette année.", None, None),
      ("SC-0203", "market_trend", "fact", "Tendance marché (fictive) : progression des thés glacés peu sucrés en Europe du Sud.", None, "Nouvelle formulation")],
     [("Nouvelle formulation", "to_qualify", ["SC-0201"], "vocabulaire_metier")],
     [("SC-0202", "negation")]),
    ("EC-03", "Lactea Drinks", "Boissons", "Portugal",
     [("PC-0301", "active", "Boisson lactée vanille", "Arôme vanille d'une boisson lactée.")],
     [("SC-0301", "meeting_report", "fact", "Les tarifs de la vanille ont doublé ; le client demande des pistes pour contenir le prix de revient de ses boissons lactées.", None, None),
      ("SC-0302", "meeting_report", "hypothesis", "Selon le KAM, sans confirmation, le client envisagerait peut-être une nouvelle gamme de kombuchas.", None, None),
      ("SC-0303", "project_history", "fact", "Suivi du projet PC-0301 : panel consommateurs prévu en janvier.", "PC-0301", None)],
     [("Optimisation", "detected", ["SC-0301"], "paraphrase")],
     [("SC-0302", "hypothese"), ("SC-0303", "suivi_projet")]),
    # --- Produits laitiers -------------------------------------------------------------------
    ("EC-04", "Prairie d'Ouche", "Produits laitiers", "France",
     [("PC-0401", "active", "Yaourts brassés", "Arômes fruits rouges des yaourts brassés.")],
     [("SC-0401", "meeting_report", "fact", "Le client veut élargir son offre avec une collection de crèmes desserts au caramel.", None, None),
      ("SC-0402", "project_history", "fact", "Projet PC-0401 en cours sur la gamme existante de yaourts brassés.", "PC-0401", None)],
     [("Nouvelle gamme", "to_qualify", ["SC-0401"], "paraphrase"),
      ("Extension de gamme", "detected", ["SC-0402"], "explicite")], []),
    ("EC-05", "Fromagerie Alba", "Produits laitiers", "Suisse",
     [("PC-0501", "active", "Réduction des coûts de l'arôme beurre", "Travail sur le coût de l'arôme beurre des fromages frais.")],
     [("SC-0501", "client_request", "fact", "Le client demande de retirer les arômes artificiels de ses fromages frais pour passer en clean label.", None, None),
      ("SC-0502", "meeting_report", "fact", "Le client veut réduire le coût de son arôme beurre.", None, None)],
     [("Nouvelle formulation", "to_qualify", ["SC-0501"], "vocabulaire_metier")],
     [("SC-0502", "deja_engage")]),
    ("EC-06", "Laiterie du Bocage", "Produits laitiers", "France",
     [("PC-0601", "active", "Yaourts pour une enseigne", "Fabrication de yaourts nature et aromatisés.")],
     [("SC-0601", "project_history", "fact", "Projet PC-0601 : fabrication de yaourts sous marque de distributeur pour une enseigne nationale.", "PC-0601", None),
      ("SC-0602", "meeting_report", "fact", "Aucune contrainte de coût n'a été évoquée par le client.", None, None)],
     [("Nouvelle référence", "detected", ["SC-0601"], "marque_distributeur")],
     [("SC-0602", "negation")]),
    # --- Plats préparés et sauces ------------------------------------------------------------
    ("EC-07", "Cuisines Solène", "Plats préparés et sauces", "France",
     [("PC-0701", "completed", "Sauce tomate basilic", "Arôme basilic d'une sauce tomate, livré en avril 2026.")],
     [("SC-0701", "meeting_report", "fact", "Le client cherche à réduire le sel de ses soupes sans perdre en goût.", None, None),
      ("SC-0702", "project_history", "fact", "Retour technique sur le projet terminé PC-0701 : la sauce tomate manque de rondeur.", "PC-0701", None)],
     [("Nouvelle formulation", "to_qualify", ["SC-0701"], "vocabulaire_metier"),
      ("Amélioration produit", "detected", ["SC-0702"], "explicite")], []),
    ("EC-08", "Wok & Co", "Plats préparés et sauces", "Pays-Bas", [],
     [("SC-0801", "meeting_report", "fact", "Le client prépare une nouvelle gamme de plats asiatiques, avec un budget arômes très serré.", None, None),
      ("SC-0802", "regulation", "fact", "Règlement (UE) 2023/1545 : nouvelles obligations d'étiquetage des allergènes de parfum.", None, "Nouvelle formulation")],
     [("Nouvelle gamme", "to_qualify", ["SC-0801"], "double_signal"),
      ("Optimisation", "detected", ["SC-0801"], "double_signal")],
     [("SC-0802", "marche_seul")]),
    ("EC-09", "Brasa Sauces", "Plats préparés et sauces", "Espagne", [],
     [("SC-0901", "meeting_report", "fact", "Le client nous interroge sur des alternatives moins onéreuses pour l'arôme fumé de ses sauces barbecue.", None, None),
      ("SC-0902", "meeting_report", "fact", "Le client n'envisage pas de nouvelle formulation pour ses sauces en 2027.", None, None),
      ("SC-0903", "meeting_report", "hypothesis", "Hypothèse du KAM : le client pourrait vouloir des sauces végétales.", None, None)],
     [("Optimisation", "detected", ["SC-0901"], "paraphrase")],
     [("SC-0902", "negation"), ("SC-0903", "hypothese")]),
    # --- Hygiène et soins --------------------------------------------------------------------
    ("EC-10", "Sève Cosmétiques", "Hygiène et soins", "France", [],
     [("SC-1001", "client_request", "fact", "Le client souhaite un parfum pour un déodorant sans sels d'aluminium.", None, None),
      ("SC-1002", "meeting_report", "fact", "Le client prépare le lancement d'une ligne de soins solaires pour l'été 2027.", None, None)],
     [("Nouvelle formulation", "to_qualify", ["SC-1001"], "vocabulaire_metier"),
      ("Nouvelle gamme", "to_qualify", ["SC-1002"], "paraphrase")], []),
    ("EC-11", "Lavanda Home", "Hygiène et soins", "Italie",
     [("PC-1101", "completed", "Parfum lessive", "Parfum d'une lessive liquide, livré en février 2026."),
      ("PC-1102", "active", "Nouvelle formulation du gel douche", "Reformulation du parfum du gel douche.")],
     [("SC-1101", "project_history", "fact", "Après la livraison du projet PC-1101, le client remonte une tenue du parfum insuffisante sur le linge sec.", "PC-1101", None),
      ("SC-1102", "client_request", "fact", "Le client demande une nouvelle formulation de son gel douche.", None, None)],
     [("Amélioration produit", "detected", ["SC-1101"], "paraphrase")],
     [("SC-1102", "deja_engage")]),
    ("EC-12", "Lumen Maison", "Hygiène et soins", "Belgique",
     [("PC-1201", "active", "Bougies parfumées", "Parfums des bougies du client.")],
     [("SC-1201", "meeting_report", "fact", "Le client a indiqué que le prix n'est pas un frein pour son nouveau parfum d'ambiance.", None, None),
      ("SC-1202", "project_history", "fact", "Projet PC-1201 en cours sur la gamme existante de bougies parfumées.", "PC-1201", None),
      ("SC-1203", "market_trend", "fact", "Tendance marché (fictive) : essor des parfums d'ambiance naturels.", None, "Nouvelle gamme")],
     [("Extension de gamme", "detected", ["SC-1202"], "explicite")],
     [("SC-1201", "negation"), ("SC-1203", "marche_seul")]),
]


def construire():
    gen.C = C
    clients, projets, signaux, attendu = gen.construire()
    for s in signaux:  # les projets cités sont dans le dossier controle/
        if s["source_ref"]:
            s["source_ref"] = s["source_ref"].replace("eval_detection/", "eval_detection/controle/")
    return clients, projets, signaux, attendu


def ecrire():
    SORTIE.mkdir(exist_ok=True)
    for nom, contenu in zip(("clients", "projects", "signals", "attendu"), construire()):
        (SORTIE / f"{nom}.json").write_text(json.dumps(contenu, ensure_ascii=False, indent=2) + "\n",
                                            encoding="utf-8")


if __name__ == "__main__":
    ecrire()
    print("Jeu de contrôle écrit dans", SORTIE)

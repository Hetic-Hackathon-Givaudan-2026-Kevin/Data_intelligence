"""Jeu d'évaluation de la détection des opportunités (DATA-US07) sur 4 spécialités Givaudan.

Usage, depuis la racine du repo :
    python data/eval_detection/generer_jeu.py

Écrit clients.json, projects.json, signals.json (même format que data/demo_v2) et attendu.json
(la vérité terrain : ce qu'un commercial attendrait, écrit sans regarder les mots-clés des règles).

Tout est fictif : clients, projets, signaux de marché marqués « fictif ». Seul le règlement
(UE) 2023/1545 est un fait réel. 6 clients par spécialité, même mélange de cas dans chaque
spécialité, mais avec le vocabulaire propre au métier.
"""

import json
from pathlib import Path

DOSSIER = Path(__file__).resolve().parent

SPECIALITES = {
    "Boissons": "Taste & Wellbeing",
    "Produits laitiers": "Taste & Wellbeing",
    "Plats préparés et sauces": "Taste & Wellbeing",
    "Hygiène et soins": "Fragrance & Beauty",
}

# Types de cas (colonnes du rapport). « positif » : une opportunité est attendue ; « piège » : aucune.
TYPES_CAS = {
    "explicite": "positif", "paraphrase": "positif", "vocabulaire_metier": "positif",
    "double_signal": "positif", "marque_distributeur": "positif",
    "hypothese": "piege", "deja_engage": "piege", "negation": "piege",
    "marche_seul": "piege", "suivi_projet": "piege",
}

# Chaque client : (id, nom, spécialité, pays, projets, signaux, attendu, pièges)
#   projet  : (id, statut, nom, description)
#   signal  : (id, source_type, evidence_type, description, projet cité | None, catégorie si marché)
#   attendu : (catégorie, statut, [signaux], type de cas)
#   piège   : (signal, type de cas)  -> ce signal ne doit créer aucune opportunité
C = []

# --- Boissons --------------------------------------------------------------------------------
C += [
    ("E-01", "Brisane Boissons", "Boissons", "France",
     [("PE-0101", "completed", "Limonade citron", "Arôme citron d'une limonade, livré en mars 2026."),
      ("PE-0102", "active", "Thé glacé pêche", "Arôme pêche pour un thé glacé.")],
     [("SE-0101", "meeting_report", "fact", "Compte rendu du 04/11/2026 : le client veut lancer une nouvelle gamme d'eaux aromatisées pour l'été 2027.", None, None),
      ("SE-0102", "project_history", "fact", "Retour technique du client sur le projet terminé PE-0101 : note citron jugée trop amère après trois mois en rayon.", "PE-0101", None),
      ("SE-0103", "market_trend", "fact", "Tendance marché (fictive) : hausse des lancements d'eaux aromatisées en Europe.", None, "Nouvelle gamme")],
     [("Nouvelle gamme", "to_qualify", ["SE-0101", "SE-0103"], "explicite"),
      ("Amélioration produit", "detected", ["SE-0102"], "explicite")], []),
    ("E-02", "Aquilon Drinks", "Boissons", "Belgique", [],
     [("SE-0201", "meeting_report", "fact", "Le client prépare le lancement d'une ligne de boissons énergisantes pour 2027.", None, None),
      ("SE-0202", "client_request", "fact", "Le client demande de reformuler son soda cola sans benzoate de sodium.", None, None),
      ("SE-0203", "meeting_report", "fact", "Le prix du jus de citron concentré a fortement augmenté et pèse sur les marges du client.", None, None)],
     [("Nouvelle gamme", "to_qualify", ["SE-0201"], "paraphrase"),
      ("Nouvelle formulation", "to_qualify", ["SE-0202"], "paraphrase"),
      ("Optimisation", "detected", ["SE-0203"], "paraphrase")], []),
    ("E-03", "Ondine Soft", "Boissons", "Espagne",
     [("PE-0301", "active", "Nouvelle formulation du tonic", "Reformulation du tonic pour réduire son amertume.")],
     [("SE-0301", "meeting_report", "hypothesis", "Impression du KAM, non confirmée : le client pourrait s'intéresser à une nouvelle gamme de boissons protéinées.", None, None),
      ("SE-0302", "client_request", "fact", "Le client relance sa demande de nouvelle formulation du tonic.", None, None)],
     [], [("SE-0301", "hypothese"), ("SE-0302", "deja_engage")]),
    ("E-04", "Kilda Water", "Boissons", "Irlande",
     [("PE-0401", "active", "Eau pétillante framboise", "Arôme framboise pour une eau pétillante.")],
     [("SE-0401", "meeting_report", "fact", "Compte rendu : pour ce projet, le budget n'est pas un frein selon le client.", None, None),
      ("SE-0402", "regulation", "fact", "Taxe britannique sur les boissons sucrées : les boissons lactées y seront soumises à partir du 01/01/2028 (fait public, simplifié pour la démo).", None, "Optimisation"),
      ("SE-0403", "project_history", "fact", "Suivi du projet PE-0401 : échantillon validé par le client le 02/11/2026.", "PE-0401", None)],
     [], [("SE-0401", "negation"), ("SE-0402", "marche_seul"), ("SE-0403", "suivi_projet")]),
    ("E-05", "Sirocco Juices", "Boissons", "Maroc",
     [("PE-0501", "active", "Nectar mangue", "Renforcer la note mangue des nectars du client.")],
     [("SE-0501", "project_history", "fact", "Le projet PE-0501 porte sur la gamme existante de nectars du client.", "PE-0501", None),
      ("SE-0502", "client_request", "fact", "Le client demande de baisser de 30 % le sucre de ses nectars sans perdre le goût fruité.", None, None)],
     [("Extension de gamme", "detected", ["SE-0501"], "explicite"),
      ("Nouvelle formulation", "to_qualify", ["SE-0502"], "vocabulaire_metier")], []),
    ("E-06", "Polaris Brew", "Boissons", "Danemark", [],
     [("SE-0601", "meeting_report", "fact", "Compte rendu du 06/11/2026 : le client veut une nouvelle gamme de bières sans alcool, avec un budget serré.", None, None)],
     [("Nouvelle gamme", "to_qualify", ["SE-0601"], "double_signal"),
      ("Optimisation", "detected", ["SE-0601"], "double_signal")], []),
]

# --- Produits laitiers -----------------------------------------------------------------------
C += [
    ("E-07", "Laiterie des Combes", "Produits laitiers", "France",
     [("PE-0701", "completed", "Yaourt brassé fraise", "Arôme fraise d'un yaourt brassé, livré en 2025."),
      ("PE-0702", "active", "Fromage frais fines herbes", "Arôme ail et fines herbes pour un fromage frais.")],
     [("SE-0701", "client_request", "fact", "Le client souhaite une nouvelle gamme de yaourts riches en protéines.", None, None),
      ("SE-0702", "project_history", "fact", "Retour technique sur le projet terminé PE-0701 : texture granuleuse signalée par le panel de consommateurs.", "PE-0701", None),
      ("SE-0703", "market_trend", "fact", "Tendance marché (fictive) : les yaourts riches en protéines gagnent des parts en Europe.", None, "Nouvelle gamme")],
     [("Nouvelle gamme", "to_qualify", ["SE-0701", "SE-0703"], "explicite"),
      ("Amélioration produit", "detected", ["SE-0702"], "explicite")], []),
    ("E-08", "Fromagerie Albaret", "Produits laitiers", "Suisse", [],
     [("SE-0801", "meeting_report", "fact", "Le client veut se lancer sur les desserts lactés pour enfants l'an prochain.", None, None),
      ("SE-0802", "client_request", "fact", "Le client demande une version sans lactose de sa crème dessert à la vanille.", None, None),
      ("SE-0803", "meeting_report", "fact", "Les acheteurs du client demandent une baisse de 8 % du coût des arômes.", None, None)],
     [("Nouvelle gamme", "to_qualify", ["SE-0801"], "paraphrase"),
      ("Nouvelle formulation", "to_qualify", ["SE-0802"], "paraphrase"),
      ("Optimisation", "detected", ["SE-0803"], "paraphrase")], []),
    ("E-09", "Crèmerie Vallin", "Produits laitiers", "France",
     [("PE-0901", "active", "Yaourt végétal coco", "Développement d'une recette de yaourt végétal à base de coco.")],
     [("SE-0901", "client_request", "fact", "Le client demande où en est son yaourt végétal à la noix de coco.", None, None),
      ("SE-0902", "meeting_report", "hypothesis", "Le KAM suppose que le client pourrait vouloir une nouvelle gamme de kéfirs.", None, None)],
     [], [("SE-0901", "deja_engage"), ("SE-0902", "hypothese")]),
    ("E-10", "Skyrdal Mejeri", "Produits laitiers", "Norvège", [],
     [("SE-1001", "meeting_report", "fact", "Le client a précisé qu'il n'a aucune contrainte budgétaire sur le projet fromage.", None, None),
      ("SE-1002", "commodity_price", "fact", "Prix du lait en hausse de 6 % sur un an (chiffre fictif).", None, "Optimisation")],
     [], [("SE-1001", "negation"), ("SE-1002", "marche_seul")]),
    ("E-11", "Latteria Brenta", "Produits laitiers", "Italie",
     [("PE-1101", "active", "Mozzarella fumée", "Arôme fumé pour les mozzarellas du client.")],
     [("SE-1101", "project_history", "fact", "Projet PE-1101 en cours sur la gamme existante de mozzarellas.", "PE-1101", None),
      ("SE-1102", "client_request", "fact", "Le client veut remplacer l'arôme vanille de synthèse de ses crèmes par un arôme naturel.", None, None)],
     [("Extension de gamme", "detected", ["SE-1101"], "explicite"),
      ("Nouvelle formulation", "to_qualify", ["SE-1102"], "vocabulaire_metier")], []),
    ("E-12", "Mleczarnia Wisła", "Produits laitiers", "Pologne",
     [("PE-1201", "active", "Yaourt nature pour enseigne", "Yaourt nature fabriqué pour la marque de distributeur d'une enseigne.")],
     [("SE-1201", "project_history", "fact", "Le client fabrique des yaourts pour la marque de distributeur d'une enseigne locale.", "PE-1201", None),
      ("SE-1202", "client_request", "fact", "Le client demande une offre moins chère sur ses arômes fruits rouges : son budget 2027 baisse.", None, None)],
     [("Nouvelle référence", "detected", ["SE-1201"], "marque_distributeur"),
      ("Optimisation", "detected", ["SE-1202"], "explicite")], []),
]

# --- Plats préparés et sauces ----------------------------------------------------------------
C += [
    ("E-13", "Maison Ternac", "Plats préparés et sauces", "France",
     [("PE-1301", "completed", "Sauce béarnaise", "Arôme estragon pour une sauce béarnaise, livré en 2025.")],
     [("SE-1301", "meeting_report", "fact", "Le client annonce une nouvelle gamme de sauces froides pour le snacking.", None, None),
      ("SE-1302", "project_history", "fact", "Retour technique sur le projet terminé PE-1301 : la sauce se sépare après congélation.", "PE-1301", None)],
     [("Nouvelle gamme", "to_qualify", ["SE-1301"], "explicite"),
      ("Amélioration produit", "detected", ["SE-1302"], "explicite")], []),
    ("E-14", "Cocina Alta", "Plats préparés et sauces", "Espagne", [],
     [("SE-1401", "meeting_report", "fact", "Le client veut élargir son offre avec des plats cuisinés végétariens.", None, None),
      ("SE-1402", "client_request", "fact", "Le client demande de retirer le glutamate de ses bouillons.", None, None),
      ("SE-1403", "meeting_report", "fact", "Le client trouve nos arômes fumés trop chers par rapport à la concurrence.", None, None)],
     [("Nouvelle gamme", "to_qualify", ["SE-1401"], "paraphrase"),
      ("Nouvelle formulation", "to_qualify", ["SE-1402"], "paraphrase"),
      ("Optimisation", "detected", ["SE-1403"], "paraphrase")], []),
    ("E-15", "Saveurs du Rhin", "Plats préparés et sauces", "Allemagne",
     [("PE-1501", "active", "Nouvelle formulation du fond de veau", "Nouvelle recette du fond de veau, moins grasse.")],
     [("SE-1501", "client_request", "fact", "Le client attend la nouvelle formulation de son fond de veau.", None, None),
      ("SE-1502", "meeting_report", "hypothesis", "Hypothèse du KAM : intérêt possible pour une nouvelle gamme de soupes asiatiques.", None, None)],
     [], [("SE-1501", "deja_engage"), ("SE-1502", "hypothese")]),
    ("E-16", "Atlas Épices", "Plats préparés et sauces", "Maroc", [],
     [("SE-1601", "meeting_report", "fact", "Le client dit que le coût n'est pas son critère principal : il cherche d'abord la qualité.", None, None),
      ("SE-1602", "market_trend", "fact", "Tendance marché (fictive) : hausse des recettes à teneur réduite en sel.", None, "Nouvelle formulation")],
     [], [("SE-1601", "negation"), ("SE-1602", "marche_seul")]),
    ("E-17", "Bangkok Kitchen Co.", "Plats préparés et sauces", "Thaïlande",
     [("PE-1701", "active", "Pâte de curry vert", "Arôme pour les pâtes de curry du client.")],
     [("SE-1701", "project_history", "fact", "Projet PE-1701 en cours sur la gamme existante de pâtes de curry.", "PE-1701", None),
      ("SE-1702", "client_request", "fact", "Le client veut réduire de 25 % le sel de ses bouillons sans perte de goût.", None, None)],
     [("Extension de gamme", "detected", ["SE-1701"], "explicite"),
      ("Nouvelle formulation", "to_qualify", ["SE-1702"], "vocabulaire_metier")], []),
    ("E-18", "Nordhav Seafood", "Plats préparés et sauces", "Norvège", [],
     [("SE-1801", "meeting_report", "fact", "Compte rendu du 09/11/2026 : nouvelle gamme de soupes de poisson envisagée, sous forte contrainte budgétaire.", None, None)],
     [("Nouvelle gamme", "to_qualify", ["SE-1801"], "double_signal"),
      ("Optimisation", "detected", ["SE-1801"], "double_signal")], []),
]

# --- Hygiène et soins (Fragrance & Beauty) ---------------------------------------------------
C += [
    ("E-19", "Lysa Cosmétiques", "Hygiène et soins", "France",
     [("PE-1901", "completed", "Parfum gel douche fleur d'oranger", "Parfum fleur d'oranger d'un gel douche, livré en 2025.")],
     [("SE-1901", "meeting_report", "fact", "Le client prépare une nouvelle collection de soins pour bébé.", None, None),
      ("SE-1902", "project_history", "fact", "Retour technique sur le projet terminé PE-1901 : le parfum s'estompe trop vite après la douche.", "PE-1901", None)],
     [("Nouvelle gamme", "to_qualify", ["SE-1901"], "vocabulaire_metier"),
      ("Amélioration produit", "detected", ["SE-1902"], "explicite")], []),
    ("E-20", "Brumea Care", "Hygiène et soins", "Belgique", [],
     [("SE-2001", "client_request", "fact", "Le client veut une nouvelle gamme de déodorants sans alcool.", None, None),
      ("SE-2002", "client_request", "fact", "Le client veut revoir le parfum de son shampooing pour retirer les allergènes à déclarer.", None, None),
      ("SE-2003", "meeting_report", "fact", "Le client doit réduire de 10 % le coût du parfum de ses gels douche.", None, None),
      ("SE-2004", "regulation", "fact", "Règlement (UE) 2023/1545 : étiquetage étendu des allergènes de parfum, obligatoire pour les nouveaux produits à partir du 31/07/2026 et pour les produits déjà sur le marché à partir du 31/07/2028.", None, "Nouvelle formulation")],
     [("Nouvelle gamme", "to_qualify", ["SE-2001"], "explicite"),
      ("Nouvelle formulation", "to_qualify", ["SE-2002", "SE-2004"], "vocabulaire_metier"),
      ("Optimisation", "detected", ["SE-2003"], "explicite")], []),
    ("E-21", "Verdalis Beauty", "Hygiène et soins", "Allemagne",
     [("PE-2101", "active", "Nouvelle formulation crème mains", "Nouvelle formulation du parfum de la crème mains du client.")],
     [("SE-2101", "client_request", "fact", "Le client demande l'avancement de la nouvelle formulation de sa crème mains.", None, None),
      ("SE-2102", "meeting_report", "hypothesis", "Rumeur non confirmée : le client pourrait lancer une nouvelle gamme solaire.", None, None)],
     [], [("SE-2101", "deja_engage"), ("SE-2102", "hypothese")]),
    ("E-22", "Sakuya Beauty", "Hygiène et soins", "Japon",
     [("PE-2201", "active", "Parfum lotion apaisante", "Parfum léger pour une lotion apaisante.")],
     [("SE-2201", "meeting_report", "fact", "Pas de contrainte budgétaire particulière évoquée par le client pour 2027.", None, None),
      ("SE-2202", "market_trend", "fact", "Tendance marché (fictive) : forte croissance des soins pour peaux sensibles en Asie.", None, "Nouvelle gamme"),
      ("SE-2203", "project_history", "fact", "Suivi du projet PE-2201 : tests de stabilité en cours.", "PE-2201", None)],
     [], [("SE-2201", "negation"), ("SE-2202", "marche_seul"), ("SE-2203", "suivi_projet")]),
    ("E-23", "Andina Cuidado", "Hygiène et soins", "Colombie",
     [("PE-2301", "active", "Parfum savon liquide", "Parfum pour les savons liquides du client.")],
     [("SE-2301", "project_history", "fact", "Projet PE-2301 en cours sur la gamme existante de savons liquides.", "PE-2301", None),
      ("SE-2302", "client_request", "fact", "Le client demande un parfum adapté à un shampooing solide sans microplastiques.", None, None)],
     [("Extension de gamme", "detected", ["SE-2301"], "explicite"),
      ("Nouvelle formulation", "to_qualify", ["SE-2302"], "vocabulaire_metier")], []),
    ("E-24", "Nordlys Skin", "Hygiène et soins", "Suède", [],
     [("SE-2401", "meeting_report", "fact", "Le client lance une nouvelle gamme de soins pour homme, mais son budget parfum est limité.", None, None)],
     [("Nouvelle gamme", "to_qualify", ["SE-2401"], "double_signal"),
      ("Optimisation", "detected", ["SE-2401"], "double_signal")], []),
]


def construire():
    clients, projets, signaux, attendu = [], [], [], []
    for cid, nom, spe, pays, prj, sig, att, pieges in C:
        clients.append({"id": cid, "name": nom, "sector": spe, "division": SPECIALITES[spe],
                        "country": pays, "account_manager": f"KAM {spe} (fictif)"})
        for pid, statut, pnom, desc in prj:
            projets.append({"id": pid, "client_id": cid, "name": pnom, "description": desc, "status": statut})
        for sid, typ, preuve, desc, ref, cat in sig:
            signaux.append({"id": sid, "client_id": None if cat else cid, "category": cat,
                            "description": desc, "source_type": typ, "evidence_type": preuve,
                            "source_ref": f"data/eval_detection/projects.json#{ref}" if ref else None,
                            "pour_client": cid})
        attendu.append({
            "client_id": cid, "specialite": spe,
            "opportunites": [{"category": cat, "status": st, "signal_ids": s, "type_cas": t}
                             for cat, st, s, t in att],
            "pieges": [{"signal_id": s, "type_cas": t} for s, t in pieges],
        })
    return clients, projets, signaux, attendu


def ecrire():
    for nom, contenu in zip(("clients", "projects", "signals", "attendu"), construire()):
        (DOSSIER / f"{nom}.json").write_text(json.dumps(contenu, ensure_ascii=False, indent=2) + "\n",
                                             encoding="utf-8")


if __name__ == "__main__":
    ecrire()
    print("Jeu écrit dans", DOSSIER)

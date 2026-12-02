"""Traçabilité GOR V3 : valeurs fermées, statuts et dormance, fraîcheur des signaux, preuves.

Règles tirées de « GOR — Réponses DATA et décisions de cadrage » (DATA V3, 02/12/2026) et de
« GOR — Spécifications V3.0 » (02/12/2026). Chaque règle cite sa section.

Ce module ne construit ni le jeu de données ni le rapprochement entre projets : il CONTRÔLE
ce que les autres briques produisent. Chaque fonction de contrôle renvoie une liste de
problèmes (liste vide = conforme), jamais une exception, pour qu'un rapport complet reste
possible sur un jeu entier.

Bibliothèque standard uniquement (Python 3.11).
Lancer sur un jeu : python data/gor/tracabilite.py chemin/vers/jeu.json [AAAA-MM-JJ]
"""

import json
import re
import sys
import unicodedata
from datetime import date, datetime

# --- Valeurs fermées (DATA V3 §3.1, §3.2, §5.1, §6, §7.2, §8.1) --------------------------------

SCENARIO_TYPE = {
    "SUCCESS_REPLICATION": "Réutilisation d'un projet réussi",
    "BLOCKED_PROJECT_RECOVERY": "Déblocage d'un projet",
    "SUSPENDED_PROJECT_REACTIVATION": "Réactivation d'un projet suspendu",
    "PROSPECT_OPPORTUNITY": "Opportunité sur un prospect",
    "NEW_NEED_DETECTION": "Détection d'un nouveau besoin",
}
ACCOUNT_TYPE = {"CUSTOMER": "Client", "PROSPECT": "Prospect", "DISTRIBUTOR": "Distributeur"}
ACCOUNT_SITUATION = {
    "ACTIVE_CUSTOMER": "Client actif",
    "SUCCESSFUL_PROJECT_CUSTOMER": "Client avec projet réussi",
    "BLOCKED_PROJECT_CUSTOMER": "Client avec projet bloqué",
    "DORMANT_CUSTOMER": "Client dormant",
    "KNOWN_PROSPECT": "Prospect identifié",
}
RELATIONSHIP_STATUS = {"ACTIVE": "Active", "INACTIVE": "Inactive", "ON_HOLD": "En pause", "NEW": "Nouvelle"}
COMMERCIAL_OBJECTIVE = {
    "DEVELOP_EXISTING_ACCOUNT": "Développer un client existant",
    "REPLICATE_SUCCESS": "Exploiter une réussite existante",
    "UNBLOCK_PROJECT": "Débloquer un projet",
    "REACTIVATE_ACCOUNT": "Réactiver un client ou projet",
    "CONVERT_PROSPECT": "Transformer un prospect en client",
    "IDENTIFY_NEW_NEED": "Identifier un nouveau besoin",
    "PREPARE_COMMERCIAL_ACTION": "Préparer une action commerciale",
}
NIVEAU = {"HIGH": "Élevé", "MEDIUM": "Moyen", "LOW": "Faible"}  # evidence_strength, commercial_relevance, source_reliability
FRESHNESS_STATUS = {"FRESH": "Récent", "AGING": "Bientôt périmé", "EXPIRED": "Périmé", "UNKNOWN": "Date inconnue"}
OPPORTUNITY_STATUS = {
    "NEW": "Nouvelle", "VIEWED": "Consultée", "IN_PROGRESS": "Prise en charge",
    "ON_HOLD": "Mise de côté", "REJECTED": "Écartée", "CONVERTED": "Convertie",
}
PROJECT_STATUS = {
    "INITIATED": "Démarré", "IN_PROGRESS": "En cours", "BLOCKED": "Bloqué", "SUSPENDED": "Suspendu",
    "SUCCESSFUL": "Réussi", "FAILED": "Échoué", "CANCELLED": "Annulé", "CLOSED": "Clôturé",
}
BLOCKER_CATEGORY = {
    "SENSORY_PERFORMANCE", "TECHNICAL_FEASIBILITY", "COST_CONSTRAINT", "REGULATORY_CONSTRAINT",
    "CUSTOMER_VALIDATION", "RESOURCE_CONSTRAINT", "CUSTOMER_PRIORITY", "MISSING_INFORMATION", "OTHER",
}
ROLE_IN_PROJECT = {
    "DECISION_MAKER", "PROJECT_MANAGER", "TECHNICAL_CONTACT", "R_AND_D_CONTACT",
    "MARKETING_CONTACT", "PROCUREMENT_CONTACT", "OTHER", "UNKNOWN",
}
RELATION_TYPE = {
    "SIMILAR_NEED", "SIMILAR_PROBLEM", "SIMILAR_SOLUTION", "SIMILAR_PRODUCT_CATEGORY",
    "SUCCESSFUL_REFERENCE_FOR", "POTENTIAL_RECOVERY_REFERENCE",
}
# Fenêtre de notification par type de signal, en jours (DATA V3 §5.1).
FENETRE_SIGNAL_JOURS = {
    "PRODUCT_LAUNCH": 90, "COMPANY_STRATEGY": 180, "ACQUISITION": 180, "NEW_MARKET_ENTRY": 180,
    "REGULATORY_CHANGE": 365, "NEW_PRODUCT_CATEGORY": 120, "COMPANY_EXPANSION": 180, "OTHER": 90,
}
# Propositions de cette brique, à valider (non fixées par DATA V3) :
PART_AGING = 0.8  # AGING = « approche de la limite » : au-delà de 80 % de la fenêtre.
VALIDATION_STATUS = {"VALIDATED", "PENDING", "REJECTED"}
NATURE_AFFIRMATION = {"FAIT", "RAPPROCHEMENT", "HYPOTHESE"}  # GOR V3 §3.6 : fait, rapprochement, hypothèse
MOTS_DE_GARANTIE = ("garanti", "garantie", "fonctionnera", "assuré", "assurée", "sans risque", "certain de")

# Seuils de dormance (DATA V3 §3.2) : moins de 90 j actif, 90 à 179 j inactif, 180 j et plus dormant.
SEUIL_INACTIF, SEUIL_DORMANT = 90, 180


# --- Dates ------------------------------------------------------------------------------------

def lire_date(valeur):
    """'AAAA-MM-JJ' ou ISO 8601 complet -> date ; None, vide ou 'NULL' -> None."""
    if valeur in (None, "", "NULL"):
        return None
    if isinstance(valeur, datetime):
        return valeur.date()
    if isinstance(valeur, date):
        return valeur
    texte = str(valeur).strip().replace("Z", "+00:00")
    try:
        return datetime.fromisoformat(texte).date()
    except ValueError:
        return date.fromisoformat(texte[:10])


def _vide(valeur):
    return valeur is None or (isinstance(valeur, str) and valeur.strip() in ("", "NULL"))


# --- Statuts et dormance (DATA V3 §3) ----------------------------------------------------------

def activity_status(last_activity_at, aujourd_hui):
    """ACTIVE | INACTIVE | DORMANT à partir de la dernière activité métier ; None si date absente.

    Calculé séparément du statut métier : un projet BLOCKED depuis 200 jours reste BLOCKED,
    seul son activity_status devient DORMANT (DATA V3 §3.2).
    """
    jour = lire_date(last_activity_at)
    if jour is None:
        return None
    ecart = (lire_date(aujourd_hui) - jour).days
    if ecart < SEUIL_INACTIF:
        return "ACTIVE"
    if ecart < SEUIL_DORMANT:
        return "INACTIVE"
    return "DORMANT"


def est_reference_reussie(projet):
    """Un projet ne sert de référence que s'il est SUCCESSFUL avec une preuve et une date (§3.2).

    CLOSED n'est jamais une réussite : il faut une preuve de résultat.
    """
    return projet.get("project_status") == "SUCCESSFUL" and not verifier_projet(projet)


def verifier_projet(projet):
    """Problèmes de cohérence d'un projet par rapport aux règles de statut (DATA V3 §3.1-3.2)."""
    pid = projet.get("project_id", "?")
    statut = projet.get("project_status")
    problemes = []
    if statut not in PROJECT_STATUS:
        problemes.append(f"{pid} : statut « {statut} » hors des 8 valeurs fermées (DORMANT se calcule, il ne se saisit pas)")
        return problemes
    if _vide(projet.get("source_system")):
        problemes.append(f"{pid} : système source absent")
    if statut == "SUCCESSFUL":
        if _vide(projet.get("project_outcome")):
            problemes.append(f"{pid} : SUCCESSFUL sans résultat décrit (project_outcome)")
        if _vide(projet.get("outcome_evidence_id")) and _vide(projet.get("evidence_reference")):
            problemes.append(f"{pid} : SUCCESSFUL sans preuve du résultat (outcome_evidence_id)")
        if lire_date(projet.get("outcome_validated_at")) is None and lire_date(projet.get("project_end_date")) is None:
            problemes.append(f"{pid} : SUCCESSFUL sans date de validation connue")
    if statut == "BLOCKED":
        if _vide(projet.get("current_blocker")):
            problemes.append(f"{pid} : BLOCKED sans obstacle documenté (current_blocker)")
        if projet.get("blocker_category") not in BLOCKER_CATEGORY:
            problemes.append(f"{pid} : BLOCKED avec une catégorie de blocage absente ou inconnue")
        if lire_date(projet.get("project_end_date")) is not None:
            problemes.append(f"{pid} : BLOCKED mais une date de fin est renseignée")
    if statut == "SUSPENDED":
        if _vide(projet.get("current_blocker")) and _vide(projet.get("suspension_reason")):
            problemes.append(f"{pid} : SUSPENDED sans motif documenté")
        if lire_date(projet.get("last_activity_at")) is None and lire_date(projet.get("suspended_at")) is None:
            problemes.append(f"{pid} : SUSPENDED sans date (last_activity_at ou suspended_at)")
    return problemes


def verifier_compte(compte, projets):
    """Cohérence entre la situation déclarée d'un compte et ses projets (DATA V3 §1.2, §4)."""
    aid = compte.get("account_id", "?")
    situation = compte.get("account_situation")
    problemes = []
    if compte.get("account_type") not in ACCOUNT_TYPE:
        problemes.append(f"{aid} : account_type « {compte.get('account_type')} » inconnu")
    if situation not in ACCOUNT_SITUATION:
        problemes.append(f"{aid} : account_situation « {situation} » inconnue (STRATEGIC_CUSTOMER est supprimé)")
        return problemes
    if compte.get("relationship_status") not in RELATIONSHIP_STATUS:
        problemes.append(f"{aid} : relationship_status « {compte.get('relationship_status')} » inconnu")
    siens = [p for p in projets if p.get("account_id") == aid]
    statuts = {p.get("project_status") for p in siens}
    if situation == "BLOCKED_PROJECT_CUSTOMER" and "BLOCKED" not in statuts:
        problemes.append(f"{aid} : déclaré BLOCKED_PROJECT_CUSTOMER sans projet BLOCKED")
    if situation == "SUCCESSFUL_PROJECT_CUSTOMER" and not any(est_reference_reussie(p) for p in siens):
        problemes.append(f"{aid} : déclaré SUCCESSFUL_PROJECT_CUSTOMER sans projet réussi prouvé")
    if situation == "KNOWN_PROSPECT":
        if compte.get("account_type") != "PROSPECT":
            problemes.append(f"{aid} : KNOWN_PROSPECT alors que account_type n'est pas PROSPECT")
        if not _vide(compte.get("known_need")) and not str(compte.get("known_need")).startswith("NULL"):
            problemes.append(f"{aid} : prospect associé à un besoin non confirmé (DATA V3 §10.6)")
    return problemes


# --- Fraîcheur et déduplication des signaux (DATA V3 §5) ---------------------------------------

def age_signal_jours(signal, aujourd_hui):
    """Âge réel du signal, mesuré avec published_at, jamais avec collected_at (§5.3)."""
    publie = lire_date(signal.get("published_at"))
    return None if publie is None else (lire_date(aujourd_hui) - publie).days


def freshness_status(signal, aujourd_hui):
    """FRESH | AGING | EXPIRED | UNKNOWN selon la fenêtre du type de signal (§5.1, §6.7)."""
    age = age_signal_jours(signal, aujourd_hui)
    if age is None:
        return "UNKNOWN"
    fenetre = FENETRE_SIGNAL_JOURS.get(signal.get("signal_type"), FENETRE_SIGNAL_JOURS["OTHER"])
    if age > fenetre:
        return "EXPIRED"
    return "AGING" if age > fenetre * PART_AGING else "FRESH"


def verifier_signal(signal):
    """Un signal ne peut soutenir une recommandation que s'il est sourcé, daté et identifié (GOR V3 §8.5)."""
    sid = signal.get("signal_id", "?")
    problemes = []
    if signal.get("signal_type") not in FENETRE_SIGNAL_JOURS:
        problemes.append(f"{sid} : type de signal « {signal.get('signal_type')} » inconnu")
    for champ in ("source_name", "source_url", "published_at", "collected_at"):
        if _vide(signal.get(champ)):
            problemes.append(f"{sid} : champ {champ} absent")
    if _vide(signal.get("matched_account_id")) and _vide(signal.get("account_id")):
        problemes.append(f"{sid} : aucun compte identifié pour ce signal")
    if signal.get("source_reliability") not in NIVEAU:
        problemes.append(f"{sid} : fiabilité de la source absente ou inconnue")
    publie, collecte = lire_date(signal.get("published_at")), lire_date(signal.get("collected_at"))
    if publie and collecte and collecte < publie:
        problemes.append(f"{sid} : collecté avant d'être publié")
    return problemes


def est_notifiable(signal, aujourd_hui):
    """is_notifiable : signal valide, validé et dans sa fenêtre de fraîcheur (§5.2-5.3, GOR V3 §8.5)."""
    return (
        not verifier_signal(signal)
        and signal.get("signal_status", signal.get("validation_status")) == "VALIDATED"
        and freshness_status(signal, aujourd_hui) in ("FRESH", "AGING")
    )


def _normaliser(texte):
    texte = unicodedata.normalize("NFKD", str(texte or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", texte).strip()


def cle_dedup(signal):
    """Même compte, même type, même date de publication et même titre = même événement (§5.3).

    Une nouvelle collecte d'un ancien article garde donc la même clé.
    """
    compte = signal.get("matched_account_id") or signal.get("account_id") or _normaliser(signal.get("company_name"))
    publie = lire_date(signal.get("published_at"))
    return "|".join([str(compte), str(signal.get("signal_type")), publie.isoformat() if publie else "?",
                     _normaliser(signal.get("signal_title"))])


def dedupliquer(signaux):
    """Garde un signal par événement : la première collecte, et la liste des doublons écartés."""
    gardes, doublons = {}, []
    for signal in sorted(signaux, key=lambda s: str(s.get("collected_at") or "")):
        cle = cle_dedup(signal)
        if cle in gardes:
            doublons.append(signal.get("signal_id"))
        else:
            gardes[cle] = signal
    return list(gardes.values()), doublons


class JournalNotifications:
    """Évite de notifier deux fois le même événement au même commercial (§5.3)."""

    def __init__(self):
        self._vus = set()

    def deja_notifie(self, user_id, signal):
        return (user_id, cle_dedup(signal)) in self._vus

    def noter(self, user_id, signal):
        self._vus.add((user_id, cle_dedup(signal)))


# --- Preuves et qualité (DATA V3 §9, GOR V3 §7.1 Evidence, §9.3) -------------------------------

CHAMPS_PREUVE = ("evidence_id", "source_system", "source_record_id", "created_at", "last_updated_at",
                 "validation_status", "source_reliability", "access_policy")


def verifier_preuve(preuve):
    """Une donnée sans source identifiable ne doit pas être présentée comme une preuve (§9.1)."""
    eid = preuve.get("evidence_id", "?")
    problemes = [f"{eid} : champ {c} absent" for c in CHAMPS_PREUVE if _vide(preuve.get(c))]
    if _vide(preuve.get("source_field")) and _vide(preuve.get("source_url")) and _vide(preuve.get("document_ref")):
        problemes.append(f"{eid} : ni champ source, ni document, ni URL : origine introuvable")
    if preuve.get("validation_status") not in VALIDATION_STATUS:
        problemes.append(f"{eid} : statut de validation absent ou inconnu")
    if preuve.get("source_reliability") not in NIVEAU:
        problemes.append(f"{eid} : fiabilité absente ou inconnue")
    cree, maj = lire_date(preuve.get("created_at")), lire_date(preuve.get("last_updated_at"))
    if cree and maj and maj < cree:
        problemes.append(f"{eid} : mise à jour antérieure à la création")
    return problemes


def preuve_visible(preuve, user_id, comptes):
    """Droits jusqu'à l'affichage (GOR V3 §0.7, §11).

    PUBLIC : source publique. ACCOUNT_OWNER : seul le propriétaire du compte lié la voit.
    INTERNAL_REFERENCE : projet d'un autre compte, visible seulement si les métiers l'ont validé
    comme référence présentable (reference_validated, GOR V3 §15.4).
    RESTRICTED : seuls les utilisateurs listés dans allowed_user_ids. Toute autre valeur : refus.
    En production, ces règles viennent du système source (DATA V3 §7.4).
    """
    politique = preuve.get("access_policy")
    if politique == "PUBLIC":
        return True
    if politique == "INTERNAL_REFERENCE":
        return preuve.get("reference_validated") is True
    if politique == "ACCOUNT_OWNER":
        compte = comptes.get(preuve.get("account_id"), {})
        return compte.get("account_owner_id") == user_id
    if politique == "RESTRICTED":
        return user_id in (preuve.get("allowed_user_ids") or [])
    return False


def force_des_preuves(preuves):
    """Proposition de règle pour evidence_strength (§6.4), à valider avec le Product.

    HIGH : au moins 2 preuves validées de fiabilité HIGH. MEDIUM : au moins 1 preuve validée.
    LOW : sinon. Ne dit rien de la pertinence commerciale, qui reste un axe séparé (§6.5).
    """
    valides = [p for p in preuves if not verifier_preuve(p) and p.get("validation_status") == "VALIDATED"]
    if sum(1 for p in valides if p.get("source_reliability") == "HIGH") >= 2:
        return "HIGH"
    return "MEDIUM" if valides else "LOW"


def verifier_recommandation(reco, preuves_par_id, user_id, comptes):
    """Chaque fait est relié à des preuves valides et visibles, ou marqué hypothèse (GOR V3 §9.3)."""
    rid = reco.get("opportunity_id", "?")
    problemes = []
    if reco.get("scenario_type") not in SCENARIO_TYPE:
        problemes.append(f"{rid} : scénario « {reco.get('scenario_type')} » inconnu")
    for axe in ("commercial_relevance", "evidence_strength"):
        if reco.get(axe) not in NIVEAU:
            problemes.append(f"{rid} : {axe} absent ou hors HIGH/MEDIUM/LOW (les deux axes restent séparés)")
    affirmations = reco.get("statements") or []
    if not affirmations:
        problemes.append(f"{rid} : aucune affirmation à vérifier")
    for i, phrase in enumerate(affirmations, 1):
        nature, ids = phrase.get("nature"), phrase.get("evidence_ids") or []
        if nature not in NATURE_AFFIRMATION:
            problemes.append(f"{rid} phrase {i} : nature absente (FAIT, RAPPROCHEMENT ou HYPOTHESE)")
            continue
        if nature != "HYPOTHESE" and not ids:
            problemes.append(f"{rid} phrase {i} : {nature} sans preuve ; à sourcer ou à marquer HYPOTHESE")
        for eid in ids:
            preuve = preuves_par_id.get(eid)
            if preuve is None:
                problemes.append(f"{rid} phrase {i} : preuve {eid} introuvable")
            elif verifier_preuve(preuve):
                problemes.append(f"{rid} phrase {i} : preuve {eid} incomplète")
            elif not preuve_visible(preuve, user_id, comptes):
                problemes.append(f"{rid} phrase {i} : preuve {eid} non autorisée pour {user_id}")
        texte = _normaliser(phrase.get("texte"))
        for mot in MOTS_DE_GARANTIE:
            if re.search(rf"\b{_normaliser(mot)}\b", texte):
                problemes.append(f"{rid} phrase {i} : « {mot} » présente la solution comme garantie (DATA V3 §2)")
    if reco.get("scenario_type") in ("SUCCESS_REPLICATION", "BLOCKED_PROJECT_RECOVERY") and not reco.get("limitations"):
        problemes.append(f"{rid} : aucune limite affichée ; la transférabilité doit être signalée comme à valider")
    return problemes


def verifier_relation(relation):
    """Une relation entre projets repose sur plusieurs dimensions traçables, jamais le seul secteur (§8.1)."""
    rid = relation.get("relation_id", "?")
    problemes = []
    if relation.get("relation_type") not in RELATION_TYPE:
        problemes.append(f"{rid} : type de relation « {relation.get('relation_type')} » inconnu")
    dimensions = [d for d in (relation.get("matching_dimensions") or []) if d != "industry"]
    if len(dimensions) < 2:
        problemes.append(f"{rid} : moins de 2 dimensions communes en dehors du secteur")
    if _vide(relation.get("explanation")):
        problemes.append(f"{rid} : relation sans explication")
    for axe in ("commercial_relevance", "evidence_strength"):
        if relation.get(axe) not in NIVEAU:
            problemes.append(f"{rid} : {axe} absent ou inconnu")
    return problemes


def contacts_visibles(contacts, user_id, comptes):
    """Contacts actifs, autorisés, d'un compte dont l'utilisateur est propriétaire (DATA V3 §7.4)."""
    return [
        c for c in contacts
        if c.get("is_active") and c.get("is_authorized_for_user")
        and comptes.get(c.get("account_id"), {}).get("account_owner_id") == user_id
    ]


# --- Contrôle d'un jeu complet ------------------------------------------------------------------

def controler_jeu(jeu, aujourd_hui):
    """Rapport de contrôle d'un jeu {accounts, projects, signals, evidence, relations, contacts}."""
    comptes = jeu.get("accounts", [])
    projets = jeu.get("projects", [])
    rapport = {"comptes": [], "projets": [], "signaux": [], "preuves": [], "relations": [], "contacts": []}
    for compte in comptes:
        rapport["comptes"] += verifier_compte(compte, projets)
    for projet in projets:
        rapport["projets"] += verifier_projet(projet)
    for signal in jeu.get("signals", []):
        rapport["signaux"] += verifier_signal(signal)
    for preuve in jeu.get("evidence", []):
        rapport["preuves"] += verifier_preuve(preuve)
    for relation in jeu.get("relations", []):
        rapport["relations"] += verifier_relation(relation)
    ids_comptes = {c.get("account_id") for c in comptes}
    for contact in jeu.get("contacts", []):
        if contact.get("account_id") not in ids_comptes:
            rapport["contacts"].append(f"{contact.get('contact_id')} : compte {contact.get('account_id')} inconnu")
        if contact.get("role_in_project") not in ROLE_IN_PROJECT | {None}:
            rapport["contacts"].append(f"{contact.get('contact_id')} : rôle « {contact.get('role_in_project')} » inconnu")
    rapport["activite"] = {p.get("project_id"): activity_status(p.get("last_activity_at"), aujourd_hui) for p in projets}
    rapport["fraicheur"] = {s.get("signal_id"): freshness_status(s, aujourd_hui) for s in jeu.get("signals", [])}
    return rapport


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Usage : python data/gor/tracabilite.py jeu.json [AAAA-MM-JJ]")
    with open(sys.argv[1], encoding="utf-8") as fichier:
        donnees = json.load(fichier)
    jour = date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else date.today()
    resultat = controler_jeu(donnees, jour)
    print(json.dumps(resultat, ensure_ascii=False, indent=2))
    sys.exit(1 if any(resultat[k] for k in ("comptes", "projets", "signaux", "preuves", "relations", "contacts")) else 0)

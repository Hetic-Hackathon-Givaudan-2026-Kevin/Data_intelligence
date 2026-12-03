"""Contrôle de conformité des données GOR V3 au document Product DATA V3 (02/12/2026).

Le contrôle est indépendant des scripts qui produisent les données (web/scripts/gor dans
app-hackathon) : les règles sont recopiées du PDF, pas de ce code. Il lit les fichiers
tels qu'ils sont, sans rien modifier.

Usage :
    python data/gor/controle_data_v3.py                       # cherche le dossier tout seul
    python data/gor/controle_data_v3.py --dossier C:/.../app-hackathon/web/data/gor
    python data/gor/controle_data_v3.py --rapport docs/CONTROLE_DATA_V3.md

Dossier des données : --dossier s'il est donné, sinon dans cet ordre (même logique que
trouver_dossier() dans data/api/gor_v1.py) :
1. variable d'environnement GOR_DATA_DIR : si elle est définie, seul ce dossier est essayé ;
2. sinon app-hackathon/web/data/gor, à côté du dépôt Data_intelligence ;
3. sinon data/gor/donnees_v3, la copie du jeu GOR V3 rangée dans ce dépôt.
Code de sortie : 0 si aucun écart, 1 s'il y a des écarts, 2 si les fichiers sont introuvables.
"""
import argparse
import json
import os
import re
import sys
from datetime import date
from pathlib import Path

ICI = Path(__file__).resolve().parent
DATE_DE_CALCUL = "2026-12-02"   # date fixée dans le LISEZMOI de web/data/gor

# --- Valeurs fermées recopiées du PDF -------------------------------------------------------
ACCOUNT_TYPE = {"CUSTOMER", "PROSPECT", "DISTRIBUTOR"}                              # §1.2
SITUATION = {"ACTIVE_CUSTOMER", "SUCCESSFUL_PROJECT_CUSTOMER",                      # §4
             "BLOCKED_PROJECT_CUSTOMER", "DORMANT_CUSTOMER", "KNOWN_PROSPECT"}
RELATION = {"ACTIVE", "INACTIVE", "ON_HOLD", "NEW"}                                 # §1.2
STATUT_PROJET = {"INITIATED", "IN_PROGRESS", "BLOCKED", "SUSPENDED",                # §3.1
                 "SUCCESSFUL", "FAILED", "CANCELLED", "CLOSED"}
PROJET_OUVERT = {"INITIATED", "IN_PROGRESS", "BLOCKED", "SUSPENDED"}
BLOCAGE = {"SENSORY_PERFORMANCE", "TECHNICAL_FEASIBILITY", "COST_CONSTRAINT",       # §3.2
           "REGULATORY_CONSTRAINT", "CUSTOMER_VALIDATION", "RESOURCE_CONSTRAINT",
           "CUSTOMER_PRIORITY", "MISSING_INFORMATION", "OTHER"}
FENETRE = {"PRODUCT_LAUNCH": 90, "COMPANY_STRATEGY": 180, "ACQUISITION": 180,       # §5.1
           "NEW_MARKET_ENTRY": 180, "REGULATORY_CHANGE": 365,
           "NEW_PRODUCT_CATEGORY": 120, "COMPANY_EXPANSION": 180, "OTHER": 90}
NIVEAU = {"HIGH", "MEDIUM", "LOW"}                                                  # §6.4 à §6.6
FRAICHEUR = {"FRESH", "AGING", "EXPIRED", "UNKNOWN"}                                # §6.7
SCENARIO = {"SUCCESS_REPLICATION", "BLOCKED_PROJECT_RECOVERY",                      # §6.1
            "SUSPENDED_PROJECT_REACTIVATION", "PROSPECT_OPPORTUNITY", "NEW_NEED_DETECTION"}
STATUT_PISTE = {"NEW", "VIEWED", "IN_PROGRESS", "ON_HOLD", "REJECTED", "CONVERTED"}  # §6.8
ROLE_CONTACT = {"DECISION_MAKER", "PROJECT_MANAGER", "TECHNICAL_CONTACT",           # §7.2
                "R_AND_D_CONTACT", "MARKETING_CONTACT", "PROCUREMENT_CONTACT", "OTHER", "UNKNOWN"}
CHAMPS_SIGNAL = ["signal_id", "signal_type", "signal_title", "signal_description",    # §5.2
                 "source_name", "source_url", "published_at", "collected_at",
                 "validated_at", "source_reliability", "freshness_status", "is_notifiable"]
CONTACT_OBLIGATOIRE = ["contact_id", "account_id", "first_name", "last_name",        # §7.1
                       "is_active", "is_authorized_for_user", "source_system",
                       "last_updated_at", "access_scope"]
CHAMPS_PROJET = ["project_id", "account_id", "project_name", "industry",             # §8
                 "product_category", "customer_need", "initial_problem",
                 "technical_constraint", "solution_category", "developed_expertise",
                 "project_status", "project_outcome", "outcome_evidence_id",
                 "project_start_date", "project_end_date", "last_activity_at",
                 "source_system", "source_record_id"]
ENUMS = ["account_type", "account_situation", "relationship_status", "project_status",
         "activity_status", "blocker_category", "signal_type", "signal_status",
         "source_reliability", "freshness_status", "role_in_project", "access_scope",
         "scenario_type", "lifecycle_status"]
ISO = re.compile(r"^\d{4}-\d{2}-\d{2}")
FICHIERS = ["accounts", "clients", "prospects", "projects", "signals", "contacts", "evidence",
            "opportunities", "opportunity_accounts", "opportunity_evidence", "preparations"]


# --- Lecture -------------------------------------------------------------------------------
def trouver_dossier(dossier=None):
    """--dossier s'il est donné ; sinon GOR_DATA_DIR (seule, si définie), sinon
    app-hackathon/web/data/gor près du dépôt, sinon data/gor/donnees_v3 (même logique que gor_v1)."""
    variable = os.environ.get("GOR_DATA_DIR")
    if dossier:
        candidats = [Path(dossier)]
    elif variable:
        candidats = [Path(variable).resolve()]
    else:
        racine = ICI.parents[1]          # le dépôt Data_intelligence
        candidats = [parent / "app-hackathon" / "web" / "data" / "gor"
                     for parent in (racine.parent, racine.parent.parent)]
        candidats.append(ICI / "donnees_v3")
    for c in candidats:
        if (c / "accounts.json").is_file():
            return c
    return None


def charger(dossier):
    jeu = {}
    for nom in FICHIERS:
        chemin = Path(dossier) / f"{nom}.json"
        jeu[nom] = json.loads(chemin.read_text(encoding="utf-8")) if chemin.is_file() else None
    return jeu


def charger_reference():
    doc = json.loads((ICI / "valeurs_data_v3.json").read_text(encoding="utf-8"))
    return doc["valeurs"]


# --- Contrôle ------------------------------------------------------------------------------
class Rapport:
    def __init__(self):
        self.ok, self.ecarts, self.remarques = [], [], []

    def ecart(self, regle, detail):
        self.ecarts.append((regle, detail))

    def remarque(self, regle, detail):
        self.remarques.append((regle, detail))

    def regle(self, regle, detail, avant):
        """Note une règle comme respectée si aucun écart n'a été ajouté depuis `avant`."""
        if len(self.ecarts) == avant:
            self.ok.append((regle, detail))


def _jours(debut, fin):
    return (date.fromisoformat(fin[:10]) - date.fromisoformat(debut[:10])).days


def controler(jeu, reference=None, date_de_calcul=DATE_DE_CALCUL):
    r = Rapport()
    manquants = [n for n in FICHIERS if jeu.get(n) is None]
    if manquants:
        r.ecart("fichiers", f"fichiers absents : {', '.join(manquants)}")
        return r
    comptes, projets, signaux = jeu["accounts"], jeu["projects"], jeu["signals"]
    contacts, preuves, pistes = jeu["contacts"], jeu["evidence"], jeu["opportunities"]
    par_compte = {c["account_id"]: c for c in comptes}
    par_projet = {p["project_id"]: p for p in projets}
    par_signal = {s["signal_id"]: s for s in signaux}
    par_preuve = {e["evidence_id"]: e for e in preuves}
    par_piste = {o["opportunity_id"]: o for o in pistes}
    projets_du = {}
    for p in projets:
        projets_du.setdefault(p["account_id"], []).append(p)

    # §1.2, §4 : comptes
    n = len(r.ecarts)
    if len(par_compte) != len(comptes):
        r.ecart("§1.2", "account_id en double")
    for c in comptes:
        a = c["account_id"]
        for champ in ("account_type", "account_situation", "relationship_status",
                      "account_owner_id", "industry"):
            if not c.get(champ):
                r.ecart("§1.2", f"{a} : {champ} vide")
        if c.get("account_type") not in ACCOUNT_TYPE:
            r.ecart("§1.2", f"{a} : account_type {c.get('account_type')}")
        if c.get("account_situation") not in SITUATION:
            r.ecart("§4", f"{a} : account_situation {c.get('account_situation')}")
        if c.get("relationship_status") not in RELATION:
            r.ecart("§1.2", f"{a} : relationship_status {c.get('relationship_status')}")
        if (c.get("account_type") == "PROSPECT") != (c.get("account_situation") == "KNOWN_PROSPECT"):
            r.ecart("§1.2", f"{a} : PROSPECT et KNOWN_PROSPECT ne vont pas ensemble")
    vues = {c["account_id"] for c in jeu["clients"]} | {c["account_id"] for c in jeu["prospects"]}
    if vues != set(par_compte):
        r.ecart("§1.2", "clients.json + prospects.json ne redonnent pas accounts.json")
    if any(c["account_type"] == "PROSPECT" for c in jeu["clients"]) or \
            any(c["account_type"] != "PROSPECT" for c in jeu["prospects"]):
        r.ecart("§1.2", "un prospect est dans clients.json, ou l'inverse")
    tout = json.dumps(jeu, ensure_ascii=False)
    if "STRATEGIC" in tout:
        r.ecart("§4", "STRATEGIC_CUSTOMER présent")
    r.regle("§1.2/§4", f"{len(comptes)} comptes : types, situations, relations, vues clients/prospects, pas de STRATEGIC", n)

    # §1.2 : la situation du compte est prouvée par ses projets
    n = len(r.ecarts)
    for c in comptes:
        statuts = {p["project_status"] for p in projets_du.get(c["account_id"], [])}
        s = c["account_situation"]
        if s == "SUCCESSFUL_PROJECT_CUSTOMER" and "SUCCESSFUL" not in statuts:
            r.ecart("§1.2", f"{c['account_id']} : situation réussie sans projet SUCCESSFUL")
        if s == "BLOCKED_PROJECT_CUSTOMER" and "BLOCKED" not in statuts:
            r.ecart("§1.2", f"{c['account_id']} : situation bloquée sans projet BLOCKED")
        if s == "DORMANT_CUSTOMER" and c["relationship_status"] == "ACTIVE":
            r.ecart("§1.2", f"{c['account_id']} : client dormant avec relation ACTIVE")
    r.regle("§1.2", "chaque situation de compte est appuyée par ses projets", n)

    # §1.1 : nutrition animale, comptes existants conservés
    animale = sorted(c["account_id"] for c in comptes if c["industry"] == "Animal Nutrition")
    if len(animale) >= 2 and len(comptes) >= 30:
        r.ok.append(("§1.1", f"{len(comptes)} comptes dont la nutrition animale ({', '.join(animale)})"))
    else:
        r.ecart("§1.1", f"nutrition animale {animale}, {len(comptes)} comptes")

    # §10.6 : aucun besoin non confirmé pour un prospect
    n = len(r.ecarts)
    for c in comptes:
        if c["account_type"] != "PROSPECT":
            continue
        if c.get("known_need"):
            r.ecart("§10.6", f"{c['account_id']} : known_need rempli pour un prospect")
        for p in projets_du.get(c["account_id"], []):
            if p.get("customer_need"):
                r.ecart("§10.6", f"{c['account_id']} : projet {p['project_id']} avec customer_need")
    r.regle("§10.6", "aucun besoin attribué aux prospects", n)

    # §7 : pas de coordonnées personnelles dans Account
    perso = sorted({k for c in comptes for k in c if re.search(r"email|phone|telephone|contact", k)})
    if perso:
        r.ecart("§7", f"coordonnées dans les comptes : {perso}")
    else:
        r.ok.append(("§7", "aucune coordonnée de contact dans les comptes"))

    # §3, §8, §10.4, §10.5 : projets
    n = len(r.ecarts)
    if len(par_projet) != len(projets):
        r.ecart("§8", "project_id en double")
    for p in projets:
        i = p["project_id"]
        absents = [k for k in CHAMPS_PROJET if k not in p]
        if absents:
            r.ecart("§8", f"{i} : champs absents {absents}")
        if p.get("project_status") not in STATUT_PROJET:
            r.ecart("§3.1", f"{i} : project_status {p.get('project_status')}")
        compte = par_compte.get(p["account_id"])
        if compte is None:
            r.ecart("liens", f"{i} : compte {p['account_id']} inconnu")
        elif p.get("industry") != compte["industry"]:
            r.ecart("§8", f"{i} : industry différente de celle du compte")
        for d in ("project_start_date", "project_end_date", "last_activity_at", "last_updated_at"):
            if p.get(d) and not ISO.match(p[d]):
                r.ecart("format", f"{i} : {d} {p[d]!r}")
        if p.get("project_end_date") and p.get("project_start_date") and p["project_start_date"] > p["project_end_date"]:
            r.ecart("dates", f"{i} : fin avant début")
        if p.get("project_status") in PROJET_OUVERT and p.get("project_end_date"):
            r.ecart("§3.1", f"{i} : projet ouvert avec une date de fin")
        if p.get("project_status") == "BLOCKED" and (not p.get("current_blocker") or p.get("blocker_category") not in BLOCAGE):
            r.ecart("§3.2/§10.5", f"{i} : BLOCKED sans blocage identifié ou catégorie hors liste")
        elif p.get("blocker_category") and p["blocker_category"] not in BLOCAGE:
            r.ecart("§3.2", f"{i} : blocker_category {p['blocker_category']}")
        if p.get("project_status") == "SUSPENDED" and not p.get("current_blocker"):
            r.ecart("§3.2", f"{i} : SUSPENDED sans raison connue")
        if p.get("project_status") == "SUCCESSFUL":
            preuve = par_preuve.get(p.get("outcome_evidence_id"))
            if not (p.get("project_outcome") and preuve and p.get("project_end_date")):
                r.ecart("§3.2/§10.4", f"{i} : SUCCESSFUL sans résultat, preuve existante ou date de fin")
        attendu = None
        if p.get("last_activity_at"):
            jours = _jours(p["last_activity_at"], date_de_calcul)
            attendu = "ACTIVE" if jours < 90 else "INACTIVE" if jours < 180 else "DORMANT"
        if p.get("activity_status") != attendu:
            r.ecart("§3.2", f"{i} : activity_status {p.get('activity_status')} au lieu de {attendu}")
    r.regle("§3/§8/§10.4-5", f"{len(projets)} projets : 18 champs du modèle §8, statuts, blocages, "
            f"preuves des réussites, dates, activity_status recalculé au {date_de_calcul}", n)
    sans_activite = [p["project_id"] for p in projets if not p.get("last_activity_at")]
    if sans_activite:
        r.remarque("§3.2", f"{len(sans_activite)} projets sur {len(projets)} sans last_activity_at, "
                   f"donc sans activity_status (ex. {', '.join(sans_activite[:4])})")
    for p in projets:
        if p.get("project_status") == "SUCCESSFUL" and p.get("activity_status") == "DORMANT":
            r.remarque("§3", f"{p['project_id']} est SUCCESSFUL et DORMANT : conforme au calcul du §3.2, "
                       "mais le §3 dit qu'une réussite ancienne ne doit pas devenir « dormante »")

    # §5, §10.7 : signaux
    n = len(r.ecarts)
    for s in signaux:
        i = s["signal_id"]
        absents = [k for k in CHAMPS_SIGNAL if k not in s]
        if absents:
            r.ecart("§5.2", f"{i} : champs absents {absents}")
        if s.get("signal_type") not in FENETRE:
            r.ecart("§5.1", f"{i} : signal_type {s.get('signal_type')}")
        if s.get("source_reliability") not in NIVEAU:
            r.ecart("§6.6", f"{i} : source_reliability {s.get('source_reliability')}")
        if s.get("freshness_status") not in FRAICHEUR:
            r.ecart("§6.7", f"{i} : freshness_status {s.get('freshness_status')}")
        if not isinstance(s.get("is_notifiable"), bool):
            r.ecart("§5.2", f"{i} : is_notifiable n'est pas un booléen")
        if s.get("account_id") not in par_compte:
            r.ecart("liens", f"{i} : compte {s.get('account_id')} inconnu")
        if not (s.get("source_name") and s.get("source_url") and s.get("published_at")):
            r.ecart("§10.7", f"{i} : signal sans source, URL ou date de publication")
        if s.get("collected_at") and s.get("published_at") and s["collected_at"] < s["published_at"]:
            r.ecart("§5.3", f"{i} : collecté avant d'être publié")
        if not s.get("published_at"):
            attendu = {"UNKNOWN"}
        else:
            age = _jours(s["published_at"], date_de_calcul)        # §5.3 : âge sur published_at
            attendu = {"EXPIRED"} if age > FENETRE.get(s.get("signal_type"), 90) else {"FRESH", "AGING"}
        if s.get("freshness_status") not in attendu:
            r.ecart("§5.1/§6.7", f"{i} : freshness_status {s.get('freshness_status')}, attendu {sorted(attendu)}")
        if s.get("is_notifiable") and s.get("freshness_status") not in ("FRESH", "AGING"):
            r.ecart("§5.1", f"{i} : notifiable hors de sa fenêtre")
    r.regle("§5/§10.7", f"{len(signaux)} signaux : 12 champs §5.2, types, fiabilité, fraîcheur recalculée, source et URL", n)
    for s in signaux:
        if s.get("signal_status") == "VALIDATED" and not s.get("validated_at"):
            r.remarque("§5.2", f"{s['signal_id']} est VALIDATED mais validated_at est vide")

    # §7 : contacts
    n = len(r.ecarts)
    for c in contacts:
        i = c["contact_id"]
        vides = [k for k in CONTACT_OBLIGATOIRE if c.get(k) in (None, "")]
        if vides:
            r.ecart("§7.1", f"{i} : champs obligatoires vides {vides}")
        for b in ("is_active", "is_authorized_for_user"):
            if not isinstance(c.get(b), bool):
                r.ecart("§7.1", f"{i} : {b} n'est pas un booléen")
        if c.get("role_in_project") and c["role_in_project"] not in ROLE_CONTACT:
            r.ecart("§7.2", f"{i} : role_in_project {c['role_in_project']}")
        if c.get("account_id") not in par_compte:
            r.ecart("liens", f"{i} : compte {c.get('account_id')} inconnu")
    r.regle("§7.1/§7.2", f"{len(contacts)} contacts : champs obligatoires, rôles, liens", n)

    # Pistes, preuves et briefs (GOR V3 §7.1, §8.5 ; DATA V3 §6, §7.4, §9.1)
    n = len(r.ecarts)
    for o in pistes:
        i = o["opportunity_id"]
        if o.get("scenario_type") not in SCENARIO:
            r.ecart("§6.1", f"{i} : scenario_type {o.get('scenario_type')}")
        if o.get("lifecycle_status") not in STATUT_PISTE:
            r.ecart("§6.8", f"{i} : statut {o.get('lifecycle_status')}")
        for k in ("relevance", "evidence_strength"):
            if (o.get(k) or {}).get("level") not in NIVEAU:
                r.ecart("§6.4/§6.5", f"{i} : {k} sans niveau HIGH/MEDIUM/LOW")
        for pid in o.get("project_ids", []):
            if pid not in par_projet:
                r.ecart("liens", f"{i} : projet {pid} inconnu")
        for sid in o.get("signal_ids", []):
            if sid not in par_signal:
                r.ecart("liens", f"{i} : signal {sid} inconnu")
    for lien in jeu["opportunity_accounts"]:
        if lien["opportunity_id"] not in par_piste or lien["account_id"] not in par_compte:
            r.ecart("liens", f"opportunity_accounts : {lien['opportunity_id']} / {lien['account_id']} inconnu")
        for eid in lien.get("evidence_ids", []):
            if eid not in par_preuve:
                r.ecart("§9.1", f"{lien['opportunity_id']} : preuve {eid} introuvable dans evidence.json")
    preuves_de = {}
    for lien in jeu["opportunity_evidence"]:
        preuves_de.setdefault(lien["opportunity_id"], []).append(lien["evidence_id"])
        if lien["evidence_id"] not in par_preuve:
            r.ecart("§9.1", f"{lien['opportunity_id']} : preuve {lien['evidence_id']} introuvable")
    for o in pistes:
        ids = preuves_de.get(o["opportunity_id"], [])
        if not ids:
            r.ecart("§9.1", f"{o['opportunity_id']} : piste sans aucune preuve")
            continue
        # GOR V3 §8.5 : un signal sans source vérifiable ne peut pas soutenir seul une recommandation
        seules_signaux = all(par_preuve.get(e, {}).get("signal_id") for e in ids)
        if seules_signaux:
            for e in ids:
                s = par_signal.get(par_preuve[e]["signal_id"], {})
                if not s.get("source_url"):
                    r.ecart("GOR V3 §8.5", f"{o['opportunity_id']} repose seulement sur {s.get('signal_id')}, "
                            "qui n'a pas d'URL vérifiable")
    for e in preuves:
        if not (e.get("source_system") and (e.get("source_record_id") or e.get("source_url")) and e.get("source_field")):
            r.ecart("§9.1", f"{e['evidence_id']} : preuve sans système, enregistrement ou champ d'origine")
    inactifs = {f"{c['first_name']} {c['last_name']}" for c in contacts
                if not (c["is_active"] and c["is_authorized_for_user"])}
    for b in jeu["preparations"]:
        i = b["preparation_id"]
        if b.get("opportunity_id") not in par_piste or b.get("account_id") not in par_compte:
            r.ecart("liens", f"{i} : piste ou compte inconnu")
            continue
        if b.get("user_id") != par_compte[b["account_id"]]["account_owner_id"]:
            r.ecart("§7.4", f"{i} : préparé pour {b.get('user_id')}, qui n'est pas le propriétaire du compte")
        texte = json.dumps(b.get("structured_content", {}), ensure_ascii=False)
        for nom in inactifs:
            if nom in texte:
                r.ecart("§7.4", f"{i} : cite {nom}, contact inactif ou non autorisé")
    r.regle("pistes/preuves/briefs", f"{len(pistes)} pistes, {len(preuves)} preuves, {len(jeu['preparations'])} briefs : "
            "valeurs fermées, liens, une preuve au moins par piste, briefs réservés au propriétaire du compte, "
            "aucun contact inactif cité", n)

    # §6 : valeurs techniques en anglais UPPER_SNAKE_CASE ; données simulées marquées
    lignes = [x for nom in FICHIERS for x in jeu[nom]]
    mauvais = sorted({(k, x[k]) for x in lignes for k in ENUMS
                      if isinstance(x.get(k), str) and not re.fullmatch(r"[A-Z][A-Z0-9_]*", x[k])})
    if mauvais:
        r.ecart("§6", f"valeurs techniques mal écrites : {mauvais}")
    else:
        r.ok.append(("§6", "toutes les valeurs techniques sont en anglais UPPER_SNAKE_CASE"))
    non_simulees = sum(1 for x in lignes if x.get("is_simulated") is not True)
    if non_simulees:
        r.ecart("données simulées", f"{non_simulees} lignes sans is_simulated = true")
    else:
        r.ok.append(("données simulées", f"les {len(lignes)} lignes portent is_simulated = true"))

    # Valeurs du PDF (§1.3, §7.3, §8)
    if reference:
        _comparer_reference(r, reference, par_compte, par_projet, par_signal, par_preuve,
                            {c["contact_id"]: c for c in contacts})

    # §9.1 : traçabilité de chaque enregistrement
    def rempli(lst, champ):
        return f"{sum(1 for x in lst if x.get(champ) not in (None, ''))}/{len(lst)}"
    r.remarque("§9.1", "remplissage : comptes.last_updated_at " + rempli(comptes, "last_updated_at")
               + ", projets.last_updated_at " + rempli(projets, "last_updated_at")
               + ", contacts.last_updated_at " + rempli(contacts, "last_updated_at")
               + ". Pas de created_at ni de statut de validation sur les comptes et projets (le PDF n'en donne pas)")
    return r


def _comparer_reference(r, reference, par_compte, par_projet, par_signal, par_preuve, par_contact):
    differences, compares = [], 0
    for v in reference:
        rid, champ, attendu = v["id"], v["champ"], v["valeur"]
        rec = {"ACC": par_compte, "PRJ": par_projet, "SIG": par_signal, "CON": par_contact}[rid[:3]].get(rid)
        if rec is None:
            differences.append(f"{rid} absent")
            continue
        if champ in ("evidence_reference", "outcome_evidence_id"):
            champ = "outcome_evidence_id"
        if champ == "outcome_evidence":       # le texte de la preuve est rangé dans evidence.json
            obtenu = par_preuve.get(rec.get("outcome_evidence_id"), {}).get("excerpt_or_reference")
        elif champ == "account_id" and rid.startswith("SIG"):
            obtenu = rec.get("account_id", rec.get("matched_account_id"))
        elif champ not in rec:
            differences.append(f"{rid} : champ {champ} absent")
            continue
        else:
            obtenu = rec.get(champ)
        compares += 1
        if champ == "source_url":
            ok = bool(obtenu)                   # le PDF demande « une URL fictive »
        elif attendu is None:
            ok = obtenu is None
        elif isinstance(obtenu, list):
            ok = [x.lower() for x in obtenu] == [x.strip().lower() for x in str(attendu).split(",")]
        elif isinstance(attendu, str) and isinstance(obtenu, str) and champ == "source_system":
            ok = attendu.lower() == obtenu.lower()
        else:
            ok = obtenu == attendu
        if not ok:
            differences.append(f"{rid}.{champ} : PDF {attendu!r} / données {obtenu!r}")
    for d in differences:
        r.ecart("valeurs du PDF", d)
    if not differences:
        r.ok.append(("valeurs du PDF", f"{compares} valeurs des §1.3, §7.3 et §8 identiques au PDF"))


# --- Sortie --------------------------------------------------------------------------------
def en_texte(r, dossier):
    lignes = [f"Contrôle DATA V3 de {dossier}", "", f"CONFORME ({len(r.ok)} règles)"]
    lignes += [f"  ok   [{a}] {b}" for a, b in r.ok]
    lignes += ["", f"ÉCARTS ({len(r.ecarts)})"] + [f"  !!   [{a}] {b}" for a, b in r.ecarts]
    lignes += ["", f"À SIGNALER ({len(r.remarques)})"] + [f"  --   [{a}] {b}" for a, b in r.remarques]
    return "\n".join(lignes)


def en_markdown(r, dossier):
    lignes = ["# Contrôle des données GOR contre DATA V3", "",
              f"Dossier contrôlé : `{'/'.join(Path(dossier).parts[-4:])}`. Date de calcul : {DATE_DE_CALCUL}. "
              "Généré par `python data/gor/controle_data_v3.py --rapport`.", "",
              f"**{len(r.ok)} règles respectées, {len(r.ecarts)} écarts, {len(r.remarques)} points à signaler.**", "",
              "| Résultat | Règle | Détail |", "|---|---|---|"]
    lignes += [f"| Écart | {a} | {b} |" for a, b in r.ecarts]
    lignes += [f"| À signaler | {a} | {b} |" for a, b in r.remarques]
    lignes += [f"| Conforme | {a} | {b} |" for a, b in r.ok]
    return "\n".join(lignes) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dossier", help="dossier web/data/gor d'app-hackathon")
    parser.add_argument("--rapport", help="écrit aussi le résultat en Markdown dans ce fichier")
    args = parser.parse_args(argv)
    dossier = trouver_dossier(args.dossier)
    if dossier is None:
        print("Dossier des données GOR introuvable. Donne-le avec --dossier ou GOR_DATA_DIR "
              "(si elle est définie, seul ce dossier est lu), ou garde data/gor/donnees_v3.", file=sys.stderr)
        return 2
    r = controler(charger(dossier), charger_reference())
    print(en_texte(r, dossier))
    if args.rapport:
        Path(args.rapport).write_text(en_markdown(r, dossier), encoding="utf-8")
    return 1 if r.ecarts else 0


if __name__ == "__main__":
    sys.exit(main())

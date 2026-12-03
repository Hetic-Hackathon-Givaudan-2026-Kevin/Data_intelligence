"""Routes /gor/v1 : lecture des données GOR V3 de l'équipe (DATA V3), sans copie ni modification.

Les fichiers sont lus au premier appel, puis gardés en mémoire (relancer l'API après un
`pnpm run gor:build` ou une nouvelle copie).

Dossier des données, dans cet ordre (même logique que trouver_dossier() dans
data/gor/controle_data_v3.py) :
1. variable d'environnement GOR_DATA_DIR : si elle est définie, seul ce dossier est essayé ;
2. sinon app-hackathon/web/data/gor, à côté du dépôt Data_intelligence ;
3. sinon data/gor/donnees_v3, la copie du jeu GOR V3 rangée dans ce dépôt.
/gor/v1/sante dit quel dossier est lu. Si les fichiers sont introuvables, les routes /gor/v1
répondent 503 ; le reste de l'API marche.

Les décisions (POST .../decision) sont gardées dans une liste en mémoire : rien n'est écrit
sur le disque, tout est perdu à l'arrêt de l'API.
"""

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal, Optional

from fastapi import APIRouter, HTTPException, Path as Chemin, Query
from pydantic import BaseModel, Field, model_validator

ICI = Path(__file__).resolve().parent
FICHIERS = ["accounts", "contacts", "projects", "signals", "evidence", "opportunities",
            "opportunity_accounts", "opportunity_evidence", "preparations"]
SCENARIOS = Literal["SUCCESS_REPLICATION", "BLOCKED_PROJECT_RECOVERY",       # DATA V3 §6.1
                    "SUSPENDED_PROJECT_REACTIVATION", "PROSPECT_OPPORTUNITY", "NEW_NEED_DETECTION"]
CHAMPS_PREUVE = ["source_system", "source_object", "source_record_id", "source_field",
                 "excerpt_or_reference", "observed_at", "source_url"]

router = APIRouter(prefix="/gor/v1", tags=["GOR V3"])

_cache = {}          # données chargées au premier appel
DECISIONS = []       # décisions de démo, en mémoire uniquement


# --- Lecture des fichiers --------------------------------------------------------------------
def trouver_dossier():
    """GOR_DATA_DIR (seule, si définie), sinon app-hackathon/web/data/gor près du dépôt,
    sinon data/gor/donnees_v3 (même logique que controle_data_v3)."""
    variable = os.environ.get("GOR_DATA_DIR")
    if variable:
        candidats = [Path(variable).resolve()]
    else:
        racine = ICI.parents[1]                      # le dépôt Data_intelligence
        candidats = [parent / "app-hackathon" / "web" / "data" / "gor"
                     for parent in (racine.parent, racine.parent.parent)]
        candidats.append(racine / "data" / "gor" / "donnees_v3")
    for c in candidats:
        if (c / "accounts.json").is_file():
            return c
    return None


def reinitialiser():
    """Oublie les données chargées (elles seront relues au prochain appel) et les décisions."""
    _cache.clear()
    DECISIONS.clear()


def _donnees():
    if not _cache:
        dossier = trouver_dossier()
        if dossier is None or any(not (dossier / f"{n}.json").is_file() for n in FICHIERS):
            raise HTTPException(status_code=503, detail=(
                "Données GOR introuvables : vérifier GOR_DATA_DIR (si elle est définie, seul ce dossier "
                "est lu), ou placer app-hackathon à côté de Data_intelligence, ou garder data/gor/donnees_v3."))
        brut = {n: json.loads((dossier / f"{n}.json").read_text(encoding="utf-8")) for n in FICHIERS}
        _cache.update(brut)
        _cache["dossier"] = dossier
        _cache["par_compte"] = {c["account_id"]: c for c in brut["accounts"]}
        _cache["par_piste"] = {o["opportunity_id"]: o for o in brut["opportunities"]}
        _cache["par_preuve"] = {e["evidence_id"]: e for e in brut["evidence"]}
        _cache["par_brief"] = {b["preparation_id"]: b for b in brut["preparations"]}
    return _cache


def _compte(d, account_id):
    compte = d["par_compte"].get(account_id)
    if compte is None:
        raise HTTPException(status_code=404, detail="compte inconnu")
    return compte


def _piste(d, opportunity_id):
    piste = d["par_piste"].get(opportunity_id)
    if piste is None:
        raise HTTPException(status_code=404, detail="piste inconnue")
    return piste


def _comptes_vises(d, opportunity_id):
    return [lien for lien in d["opportunity_accounts"] if lien["opportunity_id"] == opportunity_id]


def _proprietaire_d_un_compte_vise(d, opportunity_id, user_id):
    return any(d["par_compte"].get(lien["account_id"], {}).get("account_owner_id") == user_id
               for lien in _comptes_vises(d, opportunity_id))


# --- Routes ----------------------------------------------------------------------------------
@router.get("/sante", summary="État des données GOR",
            description="Dit quel dossier a été lu (fin du chemin seulement), combien il y a de comptes, "
                        "de pistes et de briefs, et si toutes les lignes sont des données simulées "
                        "(`is_simulated = true`). 503 si les fichiers sont introuvables.")
def sante_gor():
    d = _donnees()
    lignes = [x for n in FICHIERS for x in d[n]]
    return {
        "dossier": "/".join(d["dossier"].parts[-4:]),
        "comptes": len(d["accounts"]),
        "pistes": len(d["opportunities"]),
        "briefs": len(d["preparations"]),
        "donnees_simulees": all(x.get("is_simulated") is True for x in lignes),
    }


@router.get("/accounts", summary="Liste des comptes",
            description="Liste courte des comptes (identifiant, nom, type, situation, secteur, pays). "
                        "`account_type` filtre sur CUSTOMER (clients) ou PROSPECT (prospects) ; "
                        "toute autre valeur donne 422.")
def lister_comptes(account_type: Optional[Literal["CUSTOMER", "PROSPECT"]] = Query(
        None, description="CUSTOMER ou PROSPECT. Sans filtre : tous les comptes.")):
    d = _donnees()
    champs = ("account_id", "account_name", "account_type", "account_situation", "industry", "country")
    return [{k: c.get(k) for k in champs} for c in d["accounts"]
            if account_type is None or c["account_type"] == account_type]


@router.get("/accounts/{account_id}", summary="Fiche d'un compte",
            description="Le compte, ses projets, ses signaux externes et les identifiants des pistes qui le "
                        "visent. 404 « compte inconnu » si l'identifiant n'existe pas (ex. ACC-999).")
def lire_compte(account_id: str = Chemin(description="Identifiant exact, ex. ACC-002.")):
    d = _donnees()
    compte = _compte(d, account_id)
    return {
        **compte,
        "projects": [p for p in d["projects"] if p["account_id"] == account_id],
        "signals": [s for s in d["signals"]
                    if s.get("account_id", s.get("matched_account_id")) == account_id],
        "opportunity_ids": sorted({lien["opportunity_id"] for lien in d["opportunity_accounts"]
                                   if lien["account_id"] == account_id}),
    }


@router.get("/accounts/{account_id}/contacts", summary="Contacts d'un compte (réservé au commercial du compte)",
            description="Seulement les contacts actifs et autorisés (`is_active` et `is_authorized_for_user`), "
                        "et seulement pour le commercial propriétaire du compte (`account_owner_id`). "
                        "403 pour un autre commercial, 404 si le compte est inconnu.")
def lister_contacts(account_id: str = Chemin(description="Identifiant exact, ex. ACC-002."),
                    user_id: str = Query(..., description="Commercial qui demande, ex. USER-002.")):
    d = _donnees()
    compte = _compte(d, account_id)
    if compte.get("account_owner_id") != user_id:
        raise HTTPException(status_code=403, detail="contacts réservés au commercial du compte")
    champs = ("contact_id", "first_name", "last_name", "job_title", "role_in_project")
    return [{k: c.get(k) for k in champs} for c in d["contacts"]
            if c["account_id"] == account_id and c.get("is_active") is True
            and c.get("is_authorized_for_user") is True]


@router.get("/opportunities", summary="Liste des pistes",
            description="Liste courte des pistes : identifiant, scénario, titre, niveaux de pertinence et de "
                        "force des preuves, comptes visés. `scenario_type` filtre sur un scénario (DATA V3 §6.1). "
                        "`user_id` ne garde que les pistes dont un compte visé appartient à ce commercial.")
def lister_pistes(scenario_type: Optional[SCENARIOS] = Query(None, description="Scénario de la piste."),
                  user_id: Optional[str] = Query(None, description="Commercial, ex. USER-002.")):
    d = _donnees()
    resultat = []
    for o in d["opportunities"]:
        i = o["opportunity_id"]
        if scenario_type and o.get("scenario_type") != scenario_type:
            continue
        if user_id and not _proprietaire_d_un_compte_vise(d, i, user_id):
            continue
        resultat.append({
            "opportunity_id": i,
            "scenario_type": o.get("scenario_type"),
            "title": o.get("title"),
            "relevance_level": (o.get("relevance") or {}).get("level"),
            "evidence_strength_level": (o.get("evidence_strength") or {}).get("level"),
            "account_ids": [lien["account_id"] for lien in _comptes_vises(d, i)],
        })
    return resultat


@router.get("/opportunities/{opportunity_id}", summary="Détail d'une piste et de ses preuves",
            description="La piste, ses comptes visés (`opportunity_accounts`) et ses preuves détaillées : "
                        "chaque lien de `opportunity_evidence` est complété par la preuve de `evidence.json` "
                        "(système, objet, enregistrement et champ d'origine, extrait, date, URL). "
                        "404 si la piste est inconnue.")
def lire_piste(opportunity_id: str = Chemin(description="Identifiant exact, ex. OPP-002.")):
    d = _donnees()
    piste = _piste(d, opportunity_id)
    preuves = []
    for lien in d["opportunity_evidence"]:
        if lien["opportunity_id"] != opportunity_id:
            continue
        preuve = d["par_preuve"].get(lien["evidence_id"], {})
        preuves.append({"evidence_id": lien["evidence_id"], "evidence_role": lien.get("evidence_role"),
                        "relevance_reason": lien.get("relevance_reason"),
                        **{k: preuve.get(k) for k in CHAMPS_PREUVE}})
    return {**piste, "accounts": _comptes_vises(d, opportunity_id), "evidence": preuves}


@router.get("/opportunities/{opportunity_id}/accounts", summary="Comptes visés par une piste",
            description="Les comptes de la piste avec le nom du compte et la raison du rapprochement "
                        "(`match_reason`). 404 si la piste est inconnue.")
def comptes_de_la_piste(opportunity_id: str = Chemin(description="Identifiant exact, ex. OPP-002.")):
    d = _donnees()
    _piste(d, opportunity_id)
    return [{"account_id": lien["account_id"],
             "account_name": d["par_compte"].get(lien["account_id"], {}).get("account_name"),
             "relevance_level": lien.get("relevance_level"),
             "match_reason": lien.get("match_reason")}
            for lien in _comptes_vises(d, opportunity_id)]


@router.get("/preparations/{preparation_id}", summary="Brief de préparation (réservé au commercial du compte)",
            description="Le brief d'une piste. `user_id` est obligatoire : 403 « brief réservé au commercial "
                        "du compte » si ce n'est pas le commercial du brief, 404 si le brief est inconnu.")
def lire_brief(preparation_id: str = Chemin(description="Identifiant exact, ex. PREP-002."),
               user_id: str = Query(..., description="Commercial qui demande, ex. USER-002.")):
    d = _donnees()
    brief = d["par_brief"].get(preparation_id)
    if brief is None:
        raise HTTPException(status_code=404, detail="brief inconnu")
    if brief.get("user_id") != user_id:
        raise HTTPException(status_code=403, detail="brief réservé au commercial du compte")
    return brief


class Decision(BaseModel):
    user_id: str = Field(description="Commercial qui décide, ex. USER-002.")
    status: Literal["IN_PROGRESS", "ON_HOLD", "REJECTED", "CONVERTED"] = Field(
        description="Nouveau statut de la piste (DATA V3 §6.8).")
    action_reference: Optional[str] = Field(
        None, description="Référence de l'action commerciale créée. Obligatoire si status = CONVERTED.")
    comment: Optional[str] = Field(None, max_length=500, description="Commentaire libre, 500 caractères au plus.")

    model_config = {"json_schema_extra": {"examples": [
        {"user_id": "USER-002", "status": "CONVERTED", "action_reference": "SF-OPP-0001",
         "comment": "Revue technique proposée au client."}]}}

    @model_validator(mode="after")
    def _reference_si_convertie(self):
        if self.status == "CONVERTED" and not (self.action_reference or "").strip():
            raise ValueError("action_reference est obligatoire quand status = CONVERTED")
        return self


@router.post("/opportunities/{opportunity_id}/decision", summary="Décision du commercial sur une piste (démo)",
             description="Enregistre en mémoire la décision du commercial : IN_PROGRESS, ON_HOLD, REJECTED ou "
                         "CONVERTED (DATA V3 §6.8). `action_reference` est obligatoire pour CONVERTED (sinon 422), "
                         "`comment` fait 500 caractères au plus. 403 si `user_id` n'est pas le commercial d'un "
                         "compte visé, 404 si la piste est inconnue. Rien n'est écrit sur le disque.")
def decider(decision: Decision,
            opportunity_id: str = Chemin(description="Identifiant exact, ex. OPP-002.")):
    d = _donnees()
    _piste(d, opportunity_id)
    if not _proprietaire_d_un_compte_vise(d, opportunity_id, decision.user_id):
        raise HTTPException(status_code=403, detail="décision réservée au commercial du compte")
    enregistree = {
        "opportunity_id": opportunity_id,
        "user_id": decision.user_id,
        "status": decision.status,
        "action_reference": decision.action_reference,
        "comment": decision.comment,
        "decided_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "enregistrement": "en mémoire, démo uniquement",
    }
    DECISIONS.append(enregistree)
    return enregistree

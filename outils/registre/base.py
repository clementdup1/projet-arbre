"""Registre local de l'arbre (référence) : une fiche JSON par ancêtre, identifiée par son numéro sosa.

registre/personnes/0032-dupin-paul-emile.json   fiche d'un ancêtre
registre/lieux.json                             lieux normalisés (variantes regroupées)
registre/lieux_alias.json                       corrections manuelles : libellé → identifiant de lieu
registre/archives.json                          site d'archives en ligne par département
registre/sites/*.md                             mode d'emploi de chaque site d'archives
"""
from __future__ import annotations

import json
import os
import tempfile
from datetime import date
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
EVENEMENTS = ("naissance", "bapteme", "mariage", "deces", "inhumation", "militaire")
STATUTS = ("verifie", "releve", "famille", "arbre", "a_verifier", "manquant")
TYPES_SOURCE = ("acte", "releve", "table_decennale", "matricule", "recensement", "presse", "famille", "arbre", "autre")


def aujourdhui() -> str:
    return date.today().isoformat()


def generation(sosa: int) -> int:
    return sosa.bit_length() - 1


def ecrire_json(chemin: Path, donnees) -> None:
    chemin = Path(chemin)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=chemin.parent, prefix=f".{chemin.name}.", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(donnees, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, chemin)


def lire_json(chemin: Path, defaut=None):
    chemin = Path(chemin)
    return json.loads(chemin.read_text(encoding="utf-8")) if chemin.exists() else defaut


def evenement_vide() -> dict:
    return {"date": None, "lieu": None, "lieu_texte": None, "statut": "manquant", "sources": []}


TYPES_COMPATIBLES = {"naissance": {"naissance", "bapteme"}, "bapteme": {"naissance", "bapteme"},
                     "deces": {"deces", "inhumation"}, "inhumation": {"deces", "inhumation"},
                     "mariage": {"mariage"}, "militaire": {"matricule", "militaire"}}


def statut_de(ev: dict, nom: str | None = None) -> str:
    """Statut déduit des sources : image de l'acte vue → verifie ; relevé/index → releve ; arbre tiers (niveau C) → arbre ; sinon a_verifier.
    Seul l'acte de l'événement compte (l'acte de mariage d'un enfant qui cite un décès n'est qu'une mention)."""
    ok = TYPES_COMPATIBLES.get(nom or "", None)
    niveaux = {s.get("niveau") for s in ev.get("sources", []) if not ok or (s.get("type_acte") or nom) in ok}
    if "A" in niveaux:
        return "verifie"
    if "B" in niveaux:
        # source familiale seule (papier manquant) : statut à part, affiché en bleu
        if all(s.get("type") == "famille" for s in ev.get("sources", [])
               if s.get("niveau") == "B" and (not ok or (s.get("type_acte") or nom) in ok)):
            return "famille"
        return "releve"
    if "C" in niveaux:
        # donnée d'un arbre tiers (FamilySearch, Geneanet…), non prouvée : rose, repasse en vert dès qu'un acte (A) ou un relevé (B) est ajouté
        return "arbre"
    return "a_verifier" if (ev.get("date") or ev.get("lieu_texte")) else "manquant"


class Registre:
    def __init__(self, racine: Path = RACINE):
        self.racine = Path(racine)
        self.dossier = self.racine / "registre"
        self.dossier_personnes = self.dossier / "personnes"
        self.lieux = lire_json(self.dossier / "lieux.json", {})
        self.alias = lire_json(self.dossier / "lieux_alias.json", {})
        self.archives = lire_json(self.dossier / "archives.json", {})
        self.elagage = lire_json(self.dossier / "elagage.json", {"branches_coupees": {}, "sans_myheritage": {}})
        self._fiches: dict[int, dict] | None = None

    # ---- fiches
    def chemin(self, fiche: dict) -> Path:
        from registre.lieux import slug
        nom = "-".join(x for x in (slug(fiche.get("nom") or ""), slug(fiche.get("prenoms") or "")) if x) or "inconnu"
        return self.dossier_personnes / f"{fiche['sosa']:04d}-{nom[:60]}.json"

    def fiches(self) -> dict[int, dict]:
        if self._fiches is None:
            self._fiches = {}
            for f in sorted(self.dossier_personnes.glob("*.json")):
                d = json.loads(f.read_text(encoding="utf-8"))
                self._fiches[d["sosa"]] = d
        return self._fiches

    def fiche(self, sosa: int) -> dict | None:
        return self.fiches().get(int(sosa))

    def sauver_fiche(self, fiche: dict) -> Path:
        for ev in EVENEMENTS:
            e = fiche.get(ev)
            if isinstance(e, dict) and "statut" in e:
                e["statut"] = statut_de(e, ev)
        fiche["maj_le"] = aujourdhui()
        cible = self.chemin(fiche)
        for ancien in self.dossier_personnes.glob(f"{fiche['sosa']:04d}-*.json"):
            if ancien != cible:
                os.replace(ancien, cible)  # renommage (nom corrigé) : pas de suppression
        ecrire_json(cible, fiche)
        self.fiches()[fiche["sosa"]] = fiche
        return cible

    def sauver_lieux(self):
        ecrire_json(self.dossier / "lieux.json", self.lieux)

    def sauver_archives(self):
        ecrire_json(self.dossier / "archives.json", self.archives)

    # ---- lieux
    def lieu(self, ident: str | None) -> dict | None:
        return self.lieux.get(ident) if ident else None

    def resoudre_lieu(self, texte: str | None) -> str | None:
        """Identifiant de lieu pour un libellé (variante connue, alias, ou nouveau lieu ajouté)."""
        from registre import lieux as L
        if not texte or not texte.strip():
            return None
        if texte in self.alias:
            return self.alias[texte]
        for ident, l in self.lieux.items():
            if texte in l["variantes"]:
                return ident
        a = L.analyser(texte)
        if not a["commune"]:
            return None
        ident = L.identifiant(a)
        if ident not in self.lieux:
            # même commune déjà connue avec département ?
            proches = [i for i, l in self.lieux.items() if L.norm(l["commune"]) == L.norm(a["commune"]) and l.get("code_dep")]
            if not a["dep"] and len(proches) == 1:
                ident = proches[0]
            else:
                self.lieux[ident] = {"id": ident, "commune": a["commune"],
                                     "departement": L.DEPARTEMENTS.get(a["dep"]) if a["dep"] else None,
                                     "code_dep": a["dep"], "pays": a["pays"], "variantes": [], "details": []}
        if texte not in self.lieux[ident]["variantes"]:
            self.lieux[ident]["variantes"].append(texte)
        self.sauver_lieux()
        return ident

    def site_archives(self, ident: str | None) -> dict | None:
        l = self.lieu(ident)
        if not l:
            return None
        return self.archives.get(l.get("code_dep") or "") or self.archives.get(l.get("pays") or "")


def au_dessus(sosa: int, coupes) -> bool:
    """Vrai si `sosa` est un ascendant (strict) d'une personne dont la branche est coupée."""
    coupes = {int(c) for c in coupes}
    s = sosa // 2
    while s >= 1:
        if s in coupes:
            return True
        s //= 2
    return False

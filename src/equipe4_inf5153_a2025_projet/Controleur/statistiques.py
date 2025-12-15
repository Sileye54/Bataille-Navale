from __future__ import annotations

from typing import Any, Dict, List

from ..Modele.bd import BD


class Statistiques:
    """
    Gestionnaire de statistiques de partie (persistantes via SQLite).

    Stocke pour chaque joueur :
      - victoires / defaites
      - tirs reussis / tirs totaux (utilises pour coups joues et precision)
    """

    def __init__(self, bd: BD | None = None):
        self.bd = bd or BD()

    def _nom(self, joueur: Any) -> str:
        return getattr(joueur, "nom", str(joueur))

    def enregistrer_tir(self, joueur: Any, resultat: str) -> None:
        """
        Memorise un tir pour le joueur en indiquant s'il est reussi.
        resultat: "A_L_EAU" ou "EAU" -> echec, le reste compte comme reussi.
        """
        nom_joueur = self._nom(joueur)
        tir_reussi = resultat not in ("A_L_EAU", "EAU")
        self.bd.enregistrer_tir(nom_joueur, tir_reussi)

    def enregistrer_fin_partie(self, gagnant: Any | None, perdant: Any | None) -> None:
        nom_gagnant = self._nom(gagnant) if gagnant else None
        nom_perdant = self._nom(perdant) if perdant else None
        self.bd.enregistrer_resultat_partie(nom_gagnant, nom_perdant)

    def recuperer_statistiques(self, joueur: Any) -> Dict[str, Any]:
        nom = self._nom(joueur)
        stats = self.bd.lire_statistiques(nom)
        tirs_total = stats.get("tirs_total", 0)
        tirs_reussis = stats.get("tirs_reussis", 0)
        stats["coups_joues"] = tirs_total
        stats["taux_precision"] = (tirs_reussis / tirs_total) if tirs_total else 0.0
        return stats

    def recuperer_toutes_statistiques(self) -> List[Dict[str, Any]]:
        tableau = []
        for joueur, victoires, defaites, tirs_total, tirs_reussis in self.bd.lire_toutes_statistiques():
            taux = (tirs_reussis / tirs_total) if tirs_total else 0.0
            tableau.append({
                "joueur": joueur,
                "victoires": victoires,
                "defaites": defaites,
                "coups_joues": tirs_total,
                "taux_precision": taux,
            })
        return tableau

    def formatter_statistiques(self, stats: Dict[str, Any]) -> str:
        return (
            f"Joueur: {stats.get('joueur', 'Inconnu')} | "
            f"Victoires: {stats.get('victoires', 0)} | "
            f"Defaites: {stats.get('defaites', 0)} | "
            f"Coups joues: {stats.get('coups_joues', 0)} | "
            f"Precision: {stats.get('taux_precision', 0.0):.2%}"
        )

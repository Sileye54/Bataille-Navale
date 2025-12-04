from __future__ import annotations

from typing import Iterable, Set, Tuple

from ..Modele.grille import Grille
from ..Modele.navire import Navire, Torpilleur, SousMarin

Coordonnee = Tuple[int, int]


class Joueur:

    def __init__(self, nom: str = "Joueur", taille_grille: int = 10, grille: Grille | None = None):
        self.nom = nom
        self.grille = grille or Grille(taille_grille)
        self.tirs_effectues: Set[Coordonnee] = set()
        self.tirs_recus: Set[Coordonnee] = set()

    @property
    def taille_grille(self) -> int:
        return len(self.grille.cases)

    def placer_navire(self, navire: Navire, positions: Iterable[Coordonnee]) -> None:
        if not self.grille.placer_navire(navire, positions):
            raise ValueError("Chevauchement ou position invalide pour le navire")

    def recevoir_tir(self, position: Coordonnee):
        x, y = position
        self.tirs_recus.add(position)
        resultat = self.grille.tirer(x, y)
        if resultat == "EAU":
            return "A_L_EAU"
        return resultat

    def enregistrer_tir(self, position: Coordonnee, resultat: str) -> None:
        if position in self.tirs_effectues:
            raise ValueError("Ce tir a deja ete effectue par ce joueur")
        self.tirs_effectues.add(position)

    def a_perdu(self) -> bool:
        return bool(self.grille.navires) and self.grille.toutes_navires_coules()

    def preparer_navires_defaut(self) -> None:
        if self.grille.navires:
            return
        self.placer_navire(Torpilleur(), [(0, 0), (1, 0)])
        self.placer_navire(SousMarin(), [(3, 3), (3, 4), (3, 5)])

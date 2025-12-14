from __future__ import annotations

import random
from typing import Iterable, Set, Tuple

from ..Modele.grille import Grille
from ..Modele.navire import (
    ContreTorpilleur,
    Croiseur,
    Navire,
    PorteAvion,
    SousMarin,
    Torpilleur,
)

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

    def enregistrer_tir(self, position: Coordonnee, resultat: str | None = None) -> None:
        if position in self.tirs_effectues:
            raise ValueError("Ce tir a deja ete effectue par ce joueur")
        self.tirs_effectues.add(position)

    def a_perdu(self) -> bool:
        return bool(self.grille.navires) and self.grille.toutes_navires_coules()

    def set_name(self, nom):
        self.nom = nom
        
    def get_name(self) -> str:
        return self.nom

    def preparer_navires_defaut(self) -> None:
        if self.grille.navires:
            return
        flotte = [
            PorteAvion(),
            Croiseur(),
            ContreTorpilleur(),
            SousMarin(),
            Torpilleur(),
        ]
        random.shuffle(flotte)

        for navire in flotte:
            if navire.taille > self.taille_grille:
                raise ValueError("La grille est trop petite pour placer la flotte par defaut")

            place = False
            for _ in range(200):
                orientation = random.choice(["horizontal", "vertical"])
                if orientation == "horizontal":
                    x = random.randint(0, self.taille_grille - navire.taille)
                    y = random.randint(0, self.taille_grille - 1)
                    positions = [(x + i, y) for i in range(navire.taille)]
                else:
                    x = random.randint(0, self.taille_grille - 1)
                    y = random.randint(0, self.taille_grille - navire.taille)
                    positions = [(x, y + i) for i in range(navire.taille)]

                try:
                    self.placer_navire(navire, positions)
                    place = True
                    break
                except ValueError:
                    continue

            if not place:
                raise RuntimeError("Impossible de placer la flotte par defaut sur la grille")

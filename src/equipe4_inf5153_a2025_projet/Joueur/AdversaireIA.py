import random
from typing import List, Tuple

from .Joueur import Joueur, Coordonnee


class AdversaireIA(Joueur):
    def __init__(self, nom: str = "IA", taille_grille: int = 10, graine: int | None = None):
        super().__init__(nom=nom, taille_grille=taille_grille)
        self._rng = random.Random(graine)

    def choisir_tir(self) -> Coordonnee:
        positions_possibles: List[Coordonnee] = []
        for x in range(self.taille_grille):
            for y in range(self.taille_grille):
                if (x, y) not in self.tirs_effectues:
                    positions_possibles.append((x, y))
        if not positions_possibles:
            raise RuntimeError("L'IA ne dispose plus de cases disponibles a viser")
        return self._rng.choice(positions_possibles)

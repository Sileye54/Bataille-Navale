from typing import Iterable, Tuple

from .case import Case

Coordonnee = Tuple[int, int]


class Grille:
    def __init__(self, taille: int = 10):
        self.taille = taille
        self.cases = [[Case(x, y) for x in range(taille)] for y in range(taille)]
        self.navires = []

    def _position_valide(self, x: int, y: int) -> bool:
        return 0 <= x < self.taille and 0 <= y < self.taille

    def placer_navire(self, navire, positions: Iterable[Coordonnee]):
        for x, y in positions:
            if not self._position_valide(x, y):
                return False
            if not self.cases[y][x].est_vide():
                return False
        cases = [self.cases[y][x] for x, y in positions]
        navire.placer(cases)
        self.navires.append(navire)
        return True

    def tirer(self, x, y):
        if not self._position_valide(x, y):
            raise ValueError("Coordonnee en dehors de la grille")
        return self.cases[y][x].tirer()

    def toutes_navires_coules(self):
        return all(navire.est_coule() for navire in self.navires)

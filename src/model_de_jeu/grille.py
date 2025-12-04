from model_de_jeu.case import *

class Grille:
    def __init__(self):
        self.cases = [[Case(x, y) for x in range(10)] for y in range(10)]
        self.navires = []

    def placer_navire(self, navire, positions):
        for x, y in positions:
            if not self.cases[y][x].est_vide():
                return False
        # Placer navires
        cases = [self.cases[y][x] for x, y in positions]
        navire.placer(cases)
        self.navires.append(navire)
        return True

    def tirer(self, x, y):
        return self.cases[y][x].tirer()

    def toutes_navires_coules(self):
        return all(navire.est_coule() for navire in self.navires)

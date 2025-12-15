class Navire:
    def __init__(self, nom, taille):
        self.nom = nom
        self.taille = taille
        self.positions = [] 
        self.touchees = set()

    def placer(self, cases):
        if len(cases) != self.taille:
            raise ValueError(f"Nombre de cases {len(cases)} incompatible avec la taille du navire ({self.taille})")
        self.positions = cases
        for case in cases:
            case.navire = self

    def enregistrer_touche(self, case):
        self.touchees.add((case.x, case.y))

    def est_coule(self):
        return len(self.touchees) == self.taille

class PorteAvion(Navire):
    def __init__(self):
        super().__init__("PorteAvion", 5)

class Croiseur(Navire):
    def __init__(self):
        super().__init__("Croiseur", 4)

class ContreTorpilleur(Navire):
    def __init__(self):
        super().__init__("ContreTorpilleur", 3)

class SousMarin(Navire):
    def __init__(self):
        super().__init__("SousMarin", 3)

class Torpilleur(Navire):
    def __init__(self):
        super().__init__("Torpilleur", 2)

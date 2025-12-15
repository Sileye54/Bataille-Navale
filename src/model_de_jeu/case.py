class Case:
    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y
        self.navire = None
        self.etat = "VIDE"  # vide, touché ou coulé

    def est_vide(self):
        return self.navire is None

    def tirer(self):
        if self.navire:
            self.etat = "TOUCHE"
            self.navire.enregistrer_touche(self)
            if self.navire.est_coule():
                self.etat = "COULE"
                return "COULE"
            return "TOUCHE"
        else:
            self.etat = "EAU"
            return "EAU"

from .Joueur import Joueur


class AdversaireHumain(Joueur):
    def __init__(self, nom: str = "AdversaireHumain", taille_grille: int = 10):
        super().__init__(nom=nom, taille_grille=taille_grille)

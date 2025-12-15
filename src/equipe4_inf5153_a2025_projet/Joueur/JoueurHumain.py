from typing import Iterable, List, Tuple

from .Joueur import Joueur, Coordonnee


class JoueurHumain(Joueur):
    def __init__(self, nom: str = "Humain", tirs_predefinis: Iterable[Coordonnee] | None = None, taille_grille: int = 10):
        super().__init__(nom=nom, taille_grille=taille_grille)
        self._tirs_predefinis: List[Coordonnee] = list(tirs_predefinis or [])

    def demarrer_partie(self):
        self.tirs_effectues.clear()
        self.tirs_recus.clear()

    def afficher_erreur_connexion(self):
        print("Impossible de joindre la partie.")

    def demander_tir(self) -> Tuple[int, int]:
        if self._tirs_predefinis:
            return self._tirs_predefinis.pop(0)
        raise RuntimeError("Aucun tir predefini disponible pour le joueur humain")

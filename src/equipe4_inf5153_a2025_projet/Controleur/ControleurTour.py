from typing import Tuple

from ..Joueur import Joueur
from .statistiques import Statistiques


class ControleurTour:

    def __init__(self, joueur: Joueur, adversaire: Joueur, statistiques: Statistiques | None = None):
        self.joueur = joueur
        self.adversaire = adversaire
        self.tour_actuel = "JOUEUR"
        self.statistiques = statistiques

    def effectuer_tir_joueur(self, position: Tuple[int, int]) -> str:
        if self.tour_actuel != "JOUEUR":
            raise RuntimeError("Ce n'est pas au joueur de tirer")
        resultat = self.adversaire.recevoir_tir(position)
        self.joueur.enregistrer_tir(position, resultat)
        if self.statistiques:
            self.statistiques.enregistrer_tir(self.joueur, resultat)
        self.tour_actuel = "ADVERSAIRE"
        return resultat
    
    def tir_contre_humain(self, position: Tuple[int, int]):
        if self.tour_actuel != "JOUEUR":
            raise RuntimeError("Ce n'est pas au joueur de tirer")
        self.joueur.enregistrer_tir(position)

    def traiter_tir_adversaire(self) -> Tuple[Tuple[int, int], str]:
        if self.tour_actuel != "ADVERSAIRE":
            raise RuntimeError("Ce n'est pas au tour de l'adversaire")
        position = self.adversaire.choisir_tir()
        resultat = self.joueur.recevoir_tir(position)
        self.adversaire.enregistrer_tir(position, resultat)
        if self.statistiques:
            self.statistiques.enregistrer_tir(self.adversaire, resultat)
        self.tour_actuel = "JOUEUR"
        return position, resultat
    

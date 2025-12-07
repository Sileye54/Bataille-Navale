from enum import Enum, auto
from typing import Optional

from .ControleurTour import ControleurTour
from ..Joueur import Joueur


class EtatPartie(Enum):
    PRET = auto()
    EN_COURS = auto()
    TERMINEE = auto()


class ControleurPartie:
    def __init__(self, joueur: Optional[Joueur] = None, adversaire: Optional[Joueur] = None):
        self.joueur = joueur
        self.adversaire = adversaire
        self.gagnant: Optional[Joueur] = None
        self.controleurTour: Optional[ControleurTour] = None
        self.etat_partie = EtatPartie.PRET

    def initialiser(self) -> None:
        if not self.joueur or not self.adversaire:
            raise ValueError("Les joueurs doivent etre initialises avant de demarrer la partie")
        self.controleurTour = ControleurTour(self.joueur, self.adversaire)
        self.etat_partie = EtatPartie.EN_COURS
        
    def initialiserAdversaireHumain(self, adverse : Joueur):
        if not self.adversaire:
            self.adversaire = adverse
        else:
            raise ValueError("Erreur avec la création de l'adversaire dans le controleur")

    def verifierConditionVictoire(self) -> bool:
        if not self.joueur or not self.adversaire:
            return False
        if self.joueur.a_perdu():
            self.gagnant = self.adversaire
            self.etat_partie = EtatPartie.TERMINEE
            return True
        if self.adversaire.a_perdu():
            self.gagnant = self.joueur
            self.etat_partie = EtatPartie.TERMINEE
            return True
        return False

    def verifierConditionVictoireMulti(self) -> bool:
        if not self.joueur:
            return False
        if self.joueur.a_perdu():
            self.gagnant = self.adversaire
            self.etat_partie = EtatPartie.TERMINEE
            return True
        return False

    def terminerPartie(self) -> None:
        if self.etat_partie != EtatPartie.TERMINEE:
            self.etat_partie = EtatPartie.TERMINEE

    def partieTerminee(self) -> bool:
        return self.etat_partie == EtatPartie.TERMINEE

    # Methodes placeholders pour l'interface future
    def initialiserIA(self, niveau):
        raise NotImplementedError("Initialisation de l'IA avancee non implemente")

    def consulterStatistiques(self):
        raise NotImplementedError("Consultation des statistiques non implemente")

    def consulterLeaderboard(self):
        raise NotImplementedError("Consultation du leaderboard non implemente")

    def afficherStatistiques(self):
        raise NotImplementedError("Affichage des statistiques non implemente")

    def afficherLeaderboard(self):
        raise NotImplementedError("Affichage du leaderboard non implemente")

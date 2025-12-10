from enum import Enum, auto
from typing import Optional

from .ControleurTour import ControleurTour
from .statistiques import Statistiques
from ..Joueur import Joueur


class EtatPartie(Enum):
    PRET = auto()
    EN_COURS = auto()
    TERMINEE = auto()


class ControleurPartie:
    def __init__(self, joueur: Optional[Joueur] = None, adversaire: Optional[Joueur] = None, statistiques: Optional[Statistiques] = None):
        self.joueur = joueur
        self.adversaire = adversaire
        self.gagnant: Optional[Joueur] = None
        self.controleurTour: Optional[ControleurTour] = None
        self.etat_partie = EtatPartie.PRET
        self.statistiques = statistiques or Statistiques()
        self._statistiques_enregistrees = False

    def initialiser(self) -> None:
        if not self.joueur or not self.adversaire:
            raise ValueError("Les joueurs doivent etre initialises avant de demarrer la partie")
        self.controleurTour = ControleurTour(self.joueur, self.adversaire, self.statistiques)
        self.etat_partie = EtatPartie.EN_COURS
        
    def initialiserAdversaireHumain(self, adverse : Joueur):
        if not self.adversaire:
            self.adversaire = adverse
        else:
            raise ValueError("Erreur avec la crAcation de l'adversaire dans le controleur")

    def _enregistrer_fin_partie(self, gagnant: Joueur, perdant: Joueur) -> None:
        if self._statistiques_enregistrees:
            return
        if self.statistiques:
            self.statistiques.enregistrer_fin_partie(gagnant, perdant)
        self._statistiques_enregistrees = True

    def verifierConditionVictoire(self) -> bool:
        if not self.joueur or not self.adversaire:
            return False
        if self.joueur.a_perdu():
            self.gagnant = self.adversaire
            self.etat_partie = EtatPartie.TERMINEE
            self._enregistrer_fin_partie(self.adversaire, self.joueur)
            return True
        if self.adversaire.a_perdu():
            self.gagnant = self.joueur
            self.etat_partie = EtatPartie.TERMINEE
            self._enregistrer_fin_partie(self.joueur, self.adversaire)
            return True
        return False

    def verifierConditionVictoireMulti(self) -> bool:
        if not self.joueur:
            return False
        if self.joueur.a_perdu():
            self.gagnant = self.adversaire
            self.etat_partie = EtatPartie.TERMINEE
            if self.adversaire:
                self._enregistrer_fin_partie(self.adversaire, self.joueur)
            return True
        return False

    def terminerPartie(self) -> None:
        if self.etat_partie != EtatPartie.TERMINEE:
            self.etat_partie = EtatPartie.TERMINEE

    def partieTerminee(self) -> bool:
        return self.etat_partie == EtatPartie.TERMINEE

    def consulterStatistiques(self, joueur: Optional[Joueur] = None):
        cible = joueur or self.joueur
        if not cible:
            raise ValueError("Aucun joueur specifie pour consulter les statistiques")
        return self.statistiques.recuperer_statistiques(cible)

    def afficherStatistiques(self, joueur: Optional[Joueur] = None):
        stats = self.consulterStatistiques(joueur)
        return self.statistiques.formatter_statistiques(stats)

    # Methodes placeholders pour l'interface future
    def initialiserIA(self, niveau):
        raise NotImplementedError("Initialisation de l'IA avancee non implemente")

    def consulterLeaderboard(self):
        raise NotImplementedError("Consultation du leaderboard non implemente")

    def afficherLeaderboard(self):
        raise NotImplementedError("Affichage du leaderboard non implemente")

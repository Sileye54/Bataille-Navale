from ..Controleur import ControleurPartie, GestionModeJeu
from ..Controleur.ControleurPartie import EtatPartie
from ..Joueur import AdversaireHumain, AdversaireIA, JoueurHumain


class MoteurJeu:
    def __init__(
        self,
        controleurPartie: ControleurPartie | None = None,
        gestionModeJeu: GestionModeJeu | None = None,
        joueur: JoueurHumain | None = None,
        adversaire=None,
    ):
        self.controleurPartie = controleurPartie or ControleurPartie()
        self.joueur = joueur or JoueurHumain()
        self.adversaire = adversaire
        self.gestionModeJeu = gestionModeJeu or GestionModeJeu()

    def _preparer_navires(self) -> None:
        if hasattr(self.joueur, "preparer_navires_defaut") and not self.joueur.grille.navires:
            self.joueur.preparer_navires_defaut()
        if self.adversaire and hasattr(self.adversaire, "preparer_navires_defaut") and not self.adversaire.grille.navires:
            self.adversaire.preparer_navires_defaut()

    def choisir_mode(self):
        mode = self.gestionModeJeu.afficherModesJeu()
        if mode == "SOLO":
            self.adversaire = self.adversaire or AdversaireIA()
            self.gestionModeJeu.initialiserModeIADebutant()
        elif mode == "MULTI":
            self.adversaire = self.adversaire or AdversaireHumain()
            self.gestionModeJeu.initialiserModeMultijoueur()
        elif mode == "SPECTATOR":
            self.gestionModeJeu.initialiserModeSpectateur()
        else:
            raise ValueError(f"Mode inconnu : {mode}")

        self.controleurPartie.joueur = self.joueur
        self.controleurPartie.adversaire = self.adversaire
        self._preparer_navires()
        self.controleurPartie.initialiser()

    def demarrer_jeu(self):
        self.choisir_mode()

        while not self.controleurPartie.verifierConditionVictoire():
            position = self.joueur.demander_tir()
            self.controleurPartie.controleurTour.effectuer_tir_joueur(position)

            if self.controleurPartie.verifierConditionVictoire():
                break

            self.controleurPartie.controleurTour.traiter_tir_adversaire()

        self.controleurPartie.terminerPartie()
        return self.controleurPartie.gagnant

#import ControleurPartie
#import JoueurHumain
#import AdversaireIA
#import AdversaireHumain
#import GestionModeJeu


class MoteurJeu:

    def __init__(self):
        #self.controleurPartie = ControleurPartie()
        #self.joueur = JoueurHumain()
        self.adversaire = None
        #self.gestionModeJeu = GestionModeJeu()

    def choisir_mode(self):
        mode = self.gestionModeJeu.afficherModesJeu()
        if mode == "SOLO":
            #self.adversaire = AdversaireIA()
            self.gestionModeJeu.initialiserModeIADébutant()

        elif mode == "MULTI":
            #self.adversaire = AdversaireHumain()
            self.gestionModeJeu.initialiserModeMultijoueur()

        elif mode == "SPECTATOR":
            self.gestionModeJeu.initialiserModeSpectateur()

        else:
            raise ValueError(f"Mode inconnu : {mode}")

        self.controleurPartie.joueur = self.joueur
        self.controleurPartie.adversaire = self.adversaire

    def demarrer_jeu(self):

        self.choisir_mode()

        while not self.controleurPartie.verifierConditionVictoire():

            position = self.joueur.demander_tir()
            self.controleurPartie.controleurTour.effectuerTir(position)

            if self.controleurPartie.verifierConditionVictoire():
                break

            self.controleurPartie.controleurTour.traiterTirAdversaire()

        self.controleurPartie.terminerPartie()

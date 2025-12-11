import time
from typing import Optional

from ..Controleur import ControleurPartie, GestionModeJeu
from ..Joueur import AdversaireHumain, AdversaireIA, JoueurHumain
from ..Reseau.Client import Client


class MoteurJeu:
    def __init__(
        self,
        controleurPartie: ControleurPartie | None = None,
        gestionModeJeu: GestionModeJeu | None = None,
        joueur: JoueurHumain | None = None,
        adversaire=None,
        reseau_client: Client | None = None,
    ):
        self.controleurPartie = controleurPartie or ControleurPartie()
        self.joueur = joueur or JoueurHumain()
        self.adversaire = adversaire
        self.gestionModeJeu = gestionModeJeu or GestionModeJeu()
        self.reseau_client: Optional[Client] = reseau_client
        self.tour_verrouille = False  # bloque le joueur tant que le reseau n'autorise pas le tour
        self.grilles_synchronisees = False

    def _preparer_navires(self) -> None:
        if hasattr(self.joueur, "preparer_navires_defaut") and not self.joueur.grille.navires:
            self.joueur.preparer_navires_defaut()
        if self.adversaire and hasattr(self.adversaire, "preparer_navires_defaut") and not self.adversaire.grille.navires:
            self.adversaire.preparer_navires_defaut()
        self.grilles_synchronisees = True
        if self.reseau_client:
            try:
                self.reseau_client.pretAJouer()
            except Exception:
                pass

    def choisir_mode(self):
        """
        Sélectionne le mode et instancie l'adversaire adéquat.
        - SOLO / SOLO_IA_DEBUTANT : IA aléatoire (débutant)
        - SOLO_IA_AVANCE : IA chasse-cible
        - MULTI : adversaire humain (réseau)
        - SPECTATOR : mode spectateur
        """
        mode = (self.gestionModeJeu.afficherModesJeu() or "SOLO").upper()
        if mode in ("SOLO", "SOLO_IA_DEBUTANT"):
            if not isinstance(self.adversaire, AdversaireIA):
                self.adversaire = AdversaireIA(strategie="debutant")
            self.gestionModeJeu.initialiserModeIADebutant()
        elif mode == "SOLO_IA_AVANCE":
            if not isinstance(self.adversaire, AdversaireIA):
                self.adversaire = AdversaireIA(strategie="avance")
            elif getattr(self.adversaire, "strategie", None) != "avance":
                self.adversaire = AdversaireIA(strategie="avance")
            self.gestionModeJeu.initialiserModeIAAvance()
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
            if self.tour_verrouille:
                time.sleep(0.01)
                continue

            position = self.joueur.demander_tir()
            self.controleurPartie.controleurTour.effectuer_tir_joueur(position)
            self._notifier_reseau_tir(position)

            if self.controleurPartie.verifierConditionVictoire():
                break

            self.controleurPartie.controleurTour.traiter_tir_adversaire()
            self._notifier_fin_tour()

        self.controleurPartie.terminerPartie()
        self._notifier_fin_partie()
        return self.controleurPartie.gagnant

    # ==== Gestion reseau / verrous ====
    def verrouiller_tour(self):
        self.tour_verrouille = True

    def deverrouiller_tour(self):
        self.tour_verrouille = False

    def _notifier_reseau_tir(self, position):
        if not self.reseau_client:
            return
        try:
            self.reseau_client.tir(position)
        except Exception:
            pass

    def _notifier_fin_tour(self):
        if not self.reseau_client:
            return
        try:
            self.reseau_client.finTour()
            self.verrouiller_tour()
        except Exception:
            pass

    def _notifier_fin_partie(self):
        if not self.reseau_client:
            return
        try:
            self.reseau_client.finPartie()
        except Exception:
            pass

import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from equipe4_inf5153_a2025_projet.MoteurJeu import MoteurJeu
from equipe4_inf5153_a2025_projet.Controleur import ControleurPartie, GestionModeJeu, EtatPartie 
from equipe4_inf5153_a2025_projet.Controleur.ControleurTour import ControleurTour 
from equipe4_inf5153_a2025_projet.Joueur import AdversaireIA, JoueurHumain 
from equipe4_inf5153_a2025_projet.Modele.navire import Navire, Torpilleur, SousMarin


class TestControleurTour(unittest.TestCase):
    def setUp(self):
        self.joueur = JoueurHumain(nom="Tester")
        self.adversaire = AdversaireIA(graine=0)
        self.adversaire.placer_navire(Torpilleur(), [(0, 0), (1, 0)])
        self.controleur = ControleurTour(self.joueur, self.adversaire)

    def test_effectuer_tir_retourne_les_bons_resultats(self):
        resultat_eau = self.controleur.effectuer_tir_joueur((9, 9))
        self.assertEqual(resultat_eau, "A_L_EAU")
        self.controleur.traiter_tir_adversaire()

        resultat_touche = self.controleur.effectuer_tir_joueur((0, 0))
        self.assertEqual(resultat_touche, "TOUCHE")
        self.controleur.traiter_tir_adversaire()

        resultat_coule = self.controleur.effectuer_tir_joueur((1, 0))
        self.assertEqual(resultat_coule, "COULE")


class TestMoteurJeu(unittest.TestCase):
    def test_boucle_de_jeu_termine_quand_adversaire_n_a_plus_de_navires(self):
        joueur = JoueurHumain(nom="Humain", tirs_predefinis=[(0, 0), (3, 3)])
        joueur.placer_navire(SousMarin(), [(9, 9), (8, 9), (9, 8)])

        adversaire = AdversaireIA(graine=1)
        adversaire.placer_navire(Navire("Solo1", 1), [(0, 0)])
        adversaire.placer_navire(Navire("Solo2", 1), [(3, 3)])

        moteur = MoteurJeu(
            controleurPartie=ControleurPartie(joueur, adversaire),
            gestionModeJeu=GestionModeJeu(mode_force="SOLO"),
            joueur=joueur,
            adversaire=adversaire,
        )

        gagnant = moteur.demarrer_jeu()

        self.assertIs(gagnant, joueur)
        self.assertEqual(moteur.controleurPartie.etat_partie, EtatPartie.TERMINEE)

    def test_ia_debutante_ne_repete_pas_un_tir(self):
        adversaire = AdversaireIA(taille_grille=2, graine=123)
        tirs = []
        for _ in range(4):
            position = adversaire.choisir_tir()
            tirs.append(position)
            adversaire.enregistrer_tir(position, "A_L_EAU")

        self.assertEqual(len(tirs), len(set(tirs)))
        with self.assertRaises(RuntimeError):
            adversaire.choisir_tir()


if __name__ == "__main__":
    unittest.main()

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from model_de_jeu.navire import Navire, Croiseur, PorteAvion
from model_de_jeu.case import Case


class TestNavire(unittest.TestCase):

    def test_navire_est_coule(self):
        navire = Croiseur()
        cases = [Case(0, i) for i in range(navire.taille)]
        navire.placer(cases)
        for c in cases:
            navire.enregistrer_touche(c)
        self.assertTrue(navire.est_coule())

    def test_navire_pas_coule(self):
        navire = Croiseur()
        cases = [Case(1, i) for i in range(navire.taille)]
        navire.placer(cases)
        navire.enregistrer_touche(cases[0])
        self.assertFalse(navire.est_coule())

    def test_enregistrer_touche_deux_fois(self):
        navire = Croiseur()
        cases = [Case(2, i) for i in range(navire.taille)]
        navire.placer(cases)
        navire.enregistrer_touche(cases[0])
        navire.enregistrer_touche(cases[0]) 
        self.assertFalse(navire.est_coule())

    def test_placer_navire_mauvaise_taille(self):
        navire = Croiseur()  
        wrong_cases = [Case(0, 0)]
        with self.assertRaises(Exception):
            navire.placer(wrong_cases)


if __name__ == "__main__":
    unittest.main()

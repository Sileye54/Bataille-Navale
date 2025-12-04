import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from model_de_jeu.case import Case
from model_de_jeu.navire import Navire, PorteAvion


class TestCase(unittest.TestCase):

    def test_case_vide_retourne_eau(self):
        case = Case(0, 0)
        self.assertTrue(case.est_vide())
        self.assertEqual(case.tirer(), "EAU")
        self.assertEqual(case.etat, "EAU")

    def test_tirer_une_seule_fois_sur_navire(self):
        case = Case(1, 1)
        navire = PorteAvion()
        navire.placer([case])
        res = case.tirer()
        self.assertEqual(res, "TOUCHE")
        self.assertEqual(case.etat, "TOUCHE")

    def test_tirer_deux_fois_sur_meme_case_navire(self):
        case = Case(0, 0)
        navire = Navire("Test", 1)
        navire.placer([case])
        case.tirer()
        res2 = case.tirer()  # doit rester coulé
        self.assertEqual(res2, "COULE")

    def test_tirer_navire_taille1_retourne_coule(self):
        case = Case(2, 2)
        navire = Navire("Solo", 1)
        navire.placer([case])
        res = case.tirer()
        self.assertEqual(res, "COULE")
        self.assertEqual(case.etat, "COULE")

    def test_tirer_deux_fois_sur_case_vide(self):
        case = Case(3, 3)
        case.tirer()
        res2 = case.tirer()
        self.assertEqual(res2, "EAU")
        self.assertEqual(case.etat, "EAU")


if __name__ == "__main__":
    unittest.main()

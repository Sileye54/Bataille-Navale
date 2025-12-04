import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from model_de_jeu.grille import Grille
from model_de_jeu.navire import PorteAvion, Croiseur


class TestGrille(unittest.TestCase):

    def setUp(self):
        self.grille = Grille()

    def test_placer_navire_valide(self):
        navire = PorteAvion()
        positions = [(0, i) for i in range(5)]
        self.assertTrue(self.grille.placer_navire(navire, positions))

    def test_placer_navire_chevauchement(self):
        navire1 = PorteAvion()
        navire2 = Croiseur()
        self.grille.placer_navire(navire1, [(0, i) for i in range(5)])
        self.assertFalse(self.grille.placer_navire(navire2, [(0, i) for i in range(3)]))


    def test_tir_touche(self):
        navire = Croiseur()
        positions = [(0, i) for i in range(3)]
        self.grille.placer_navire(navire, positions)
        self.assertEqual(self.grille.tirer(0, 0), "TOUCHE")

    def test_tir_eau(self):
        self.assertEqual(self.grille.tirer(4, 4), "EAU")

    def test_tir_double_sur_navire(self):
        navire = Croiseur()
        positions = [(1, i) for i in range(3)]
        self.grille.placer_navire(navire, positions)
        self.grille.tirer(1, 0)
        res2 = self.grille.tirer(1, 0)
        self.assertEqual(res2, "TOUCHE")

    def test_toutes_navires_coules(self):
        navire = PorteAvion()
        positions = [(2, i) for i in range(navire.taille)]
        self.grille.placer_navire(navire, positions)
        for (x, y) in positions:
            self.grille.tirer(x, y)
        self.assertTrue(self.grille.toutes_navires_coules())


if __name__ == "__main__":
    unittest.main()

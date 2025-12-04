import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from model_de_jeu.bd import BD


class TestBD(unittest.TestCase):

    def setUp(self):
        self.db_file = "test_temp.db"
        if os.path.exists(self.db_file):
            os.remove(self.db_file)
        self.bd = BD(self.db_file)

    def tearDown(self):
        self.bd.conn.close()
        if os.path.exists(self.db_file):
            os.remove(self.db_file)

    def test_ajouter_victoire_et_defaite(self):
        self.bd.ajouter_victoire("Alice")
        self.bd.ajouter_defaite("Bob")
        lb = self.bd.get_leaderboard()

        self.assertIn(("Alice", 1, 0), lb)
        self.assertIn(("Bob", 0, 1), lb)

    def test_ajout_plusieurs_scores_pour_meme_joueur(self):
        self.bd.ajouter_victoire("Mery")
        self.bd.ajouter_victoire("Mery")
        lb = self.bd.get_leaderboard()
        self.assertIn(("Mery", 2, 0), lb)

    def test_leaderboard_trie(self):
        self.bd.ajouter_victoire("A")
        self.bd.ajouter_victoire("B")
        self.bd.ajouter_victoire("B")

        lb = self.bd.get_leaderboard()
        self.assertEqual(lb[0][0], "B")  

    def test_aucun_joueur(self):
        self.assertEqual(self.bd.get_leaderboard(), [])


if __name__ == "__main__":
    unittest.main()

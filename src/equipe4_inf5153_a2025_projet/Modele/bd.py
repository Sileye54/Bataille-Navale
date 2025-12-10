import sqlite3
from typing import Dict, List, Tuple


class BD:
    def __init__(self, db_file="bataille_navale.db"):
        self.conn = sqlite3.connect(db_file)
        self.creer_tables()

    def creer_tables(self):
        cursor = self.conn.cursor()
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS leaderboard (
            joueur TEXT PRIMARY KEY,
            victoires INTEGER,
            defaites INTEGER
        )
        """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS statistiques (
            joueur TEXT PRIMARY KEY,
            victoires INTEGER DEFAULT 0,
            defaites INTEGER DEFAULT 0,
            tirs_total INTEGER DEFAULT 0,
            tirs_reussis INTEGER DEFAULT 0
        )
        """)
        self.conn.commit()

    def ajouter_victoire(self, joueur):
        cursor = self.conn.cursor()
        cursor.execute("INSERT OR IGNORE INTO leaderboard (joueur, victoires, defaites) VALUES (?,0,0)", (joueur,))
        cursor.execute("UPDATE leaderboard SET victoires = victoires + 1 WHERE joueur = ?", (joueur,))
        self.conn.commit()

    def ajouter_defaite(self, joueur):
        cursor = self.conn.cursor()
        cursor.execute("INSERT OR IGNORE INTO leaderboard (joueur, victoires, defaites) VALUES (?,0,0)", (joueur,))
        cursor.execute("UPDATE leaderboard SET defaites = defaites + 1 WHERE joueur = ?", (joueur,))
        self.conn.commit()

    def get_leaderboard(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM leaderboard ORDER BY victoires DESC")
        return cursor.fetchall()

    def _assurer_statistiques(self, joueur: str) -> None:
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT OR IGNORE INTO statistiques (joueur, victoires, defaites, tirs_total, tirs_reussis)
            VALUES (?, 0, 0, 0, 0)
        """, (joueur,))
        self.conn.commit()

    def enregistrer_tir(self, joueur: str, tir_reussi: bool) -> None:
        self._assurer_statistiques(joueur)
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE statistiques
               SET tirs_total = tirs_total + 1,
                   tirs_reussis = tirs_reussis + ?
             WHERE joueur = ?
        """, (1 if tir_reussi else 0, joueur))
        self.conn.commit()

    def enregistrer_resultat_partie(self, gagnant: str | None = None, perdant: str | None = None) -> None:
        cursor = self.conn.cursor()
        if gagnant:
            self._assurer_statistiques(gagnant)
            cursor.execute("UPDATE statistiques SET victoires = victoires + 1 WHERE joueur = ?", (gagnant,))
            self.ajouter_victoire(gagnant)
        if perdant:
            self._assurer_statistiques(perdant)
            cursor.execute("UPDATE statistiques SET defaites = defaites + 1 WHERE joueur = ?", (perdant,))
            self.ajouter_defaite(perdant)
        self.conn.commit()

    def lire_statistiques(self, joueur: str) -> Dict[str, int]:
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT joueur, victoires, defaites, tirs_total, tirs_reussis
              FROM statistiques
             WHERE joueur = ?
        """, (joueur,))
        row = cursor.fetchone()
        if not row:
            return {
                "joueur": joueur,
                "victoires": 0,
                "defaites": 0,
                "tirs_total": 0,
                "tirs_reussis": 0,
            }
        return {
            "joueur": row[0],
            "victoires": row[1],
            "defaites": row[2],
            "tirs_total": row[3],
            "tirs_reussis": row[4],
        }

    def lire_toutes_statistiques(self) -> List[Tuple[str, int, int, int, int]]:
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT joueur, victoires, defaites, tirs_total, tirs_reussis
              FROM statistiques
        """)
        return cursor.fetchall()

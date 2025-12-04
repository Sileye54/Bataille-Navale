import sqlite3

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

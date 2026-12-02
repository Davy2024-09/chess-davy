import os, sqlite3
from datetime import datetime

class DatabaseManager:
    def __init__(self):
        dossier = os.getenv("FLET_APP_STORAGE_DATA") or os.path.expanduser("~")
        self.db_path = os.path.join(dossier, "chess_davy.db")
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("CREATE TABLE IF NOT EXISTS progression (id INTEGER PRIMARY KEY, niveau_max INTEGER DEFAULT 1, victoires INTEGER DEFAULT 0, defaites INTEGER DEFAULT 0, nuls INTEGER DEFAULT 0)")
            conn.execute("CREATE TABLE IF NOT EXISTS parties (id INTEGER PRIMARY KEY AUTOINCREMENT, adversaire TEXT, resultat TEXT, coups INTEGER, date_partie TEXT)")
            conn.execute("INSERT OR IGNORE INTO progression (id) VALUES (1)")

    def obtenir_progression(self) -> dict:
        with sqlite3.connect(self.db_path) as conn:
            r = conn.execute("SELECT niveau_max, victoires, defaites, nuls FROM progression WHERE id = 1").fetchone()
            return {"niveau_max": r[0], "victoires": r[1], "defaites": r[2], "nuls": r[3]}

    def enregistrer_partie(self, adversaire: str, resultat: str, nb_coups: int, niveau_joue: int):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("INSERT INTO parties (adversaire, resultat, coups, date_partie) VALUES (?, ?, ?, ?)", (adversaire, resultat, nb_coups, datetime.now().strftime("%d/%m %H:%M")))
            if resultat == "Victoire":
                conn.execute("UPDATE progression SET victoires = victoires + 1, niveau_max = MAX(niveau_max, ?) WHERE id = 1", (niveau_joue + 1,))
            elif resultat == "Défaite":
                conn.execute("UPDATE progression SET defaites = defaites + 1 WHERE id = 1")
            else:
                conn.execute("UPDATE progression SET nuls = nuls + 1 WHERE id = 1")

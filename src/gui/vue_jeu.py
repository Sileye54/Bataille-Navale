import sys
import pathlib
import tkinter as tk
from tkinter import ttk

BASE_DIR = pathlib.Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from gui.menu import PageMenu
from gui.choix_ia import PageChoixIA
from gui.jeu import PageJeu
from gui.connection_multi import PageConnectionMulti
from gui.attente import PageAttente
from gui.jeu_multi import PageJeuMulti
from gui.statistiques import PageStatistiques
from gui.spectate import PageSpectate
from gui.choix_multi import PageChoixMulti
from gui.choix_game_id import PageGameID



class BatailleNavaleGUI(tk.Tk):
    def __init__(self):
        super().__init__()

        self.mode_partie = None
        self.difficulte_ia = None

        self.nom = None
        self.nom_utilisateur_multi = None
        self.phase = "placement"
        self.title("Bataille navale")
        self.geometry("1020x800")
        self.resizable(True, True)
        self.configure(bg="#0b1020")

        self._configurer_style()

        container = ttk.Frame(self, padding=10)
        container.pack(fill="both", expand=True)

        self.pages = {}
        for Page in (PageMenu, PageChoixIA, PageJeu, PageConnectionMulti, PageAttente, 
                    PageJeuMulti, PageStatistiques, PageSpectate, PageChoixMulti, PageGameID):
            page = Page(parent=container, controller=self)
            self.pages[Page.__name__] = page
            page.grid(row=0, column=0, sticky="nsew")

        self.afficher_page("PageMenu")

    def _configurer_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.layout("Image.TButton", [
            ("Button.padding", {
                "children": [
                    ("Button.label", {"sticky": "nswe"})
                ],
                "sticky": "nswe"
            })
        ])

        style.configure(
            "Image.TButton",
            padding=0,
            relief="flat",
            borderwidth=0,
            background="#0b1020"
        )

        style.map(
            "Image.TButton",
            background=[
                ("active", "#0b1020"),
                ("pressed", "#0b1020"),
                ("focus", "#0b1020")
            ],
            relief=[("pressed", "flat"), ("active", "flat")],
            borderwidth=[("pressed", 0), ("active", 0)]
        )

        style.configure("Titre.TLabel", font=("Segoe UI", 20, "bold"),
                        foreground="#e5e7eb", background="#0b1020")
        style.configure("SousTitre.TLabel", font=("Segoe UI", 12),
                        foreground="#e5e7eb", background="#0b1020")
        style.configure("Primary.TButton", font=("Segoe UI", 11, "bold"))
        style.configure("TFrame", background="#0b1020")
        style.configure("TLabelframe", background="#0b1020", foreground="#e5e7eb")
        style.configure("TLabelframe.Label", background="#0b1020", foreground="#e5e7eb")

    def afficher_page(self, nom_page: str):
        page = self.pages[nom_page]
        if nom_page == "PageStatistiques" and hasattr(page, "charger_donnees"):
            page.charger_donnees()
        page.tkraise()

    def demarrer_partie_ia(self, difficulte: str, nom: str | None = None):
        self.mode_partie = "IA"
        self.difficulte_ia = difficulte
        if nom:
            self.nom = nom

        page_jeu: PageJeu = self.pages["PageJeu"]
        if hasattr(page_jeu, "set_difficulte_ia"):
            page_jeu.set_difficulte_ia(difficulte)
        if hasattr(page_jeu, "set_nom_joueur") and self.nom:
            page_jeu.set_nom_joueur(self.nom)
        if hasattr(page_jeu, "_recommencer_partie"):
            page_jeu._recommencer_partie()
        page_jeu.maj_entete_mode(f"Partie IA - {difficulte}")
        self.afficher_page("PageJeu")

    def demarrer_partie_multijoueur(self):
        self.mode_partie = "MULTI"
        self.difficulte_ia = None

        page_jeu: PageJeu = self.pages["PageJeu"]
        page_jeu.maj_entete_mode("Mode multijoueur")
        self.afficher_page("PageJeu")

    def creer_partie(self):
        print("Creation de la partie... (non implemente)")

    def rejoindre_partie(self):
        print("Rejoindre une partie... (non implemente)")

if __name__ == "__main__":
    app = BatailleNavaleGUI()
    app.mainloop()

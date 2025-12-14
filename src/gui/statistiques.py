import tkinter as tk
from tkinter import ttk

from equipe4_inf5153_a2025_projet.Controleur.statistiques import Statistiques


class PageStatistiques(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.configure(bg="#0b1020")

        self.gestionnaire_stats = Statistiques()

        self.img_titre = tk.PhotoImage(file="src/gui/assets/stats.png")
        titre = tk.Label(
            self,
            image=self.img_titre,
            bg="#0b1020",
            borderwidth=0,
            highlightthickness=0
        )
        titre.pack(pady=(20, 10))

        cadre_tableau = ttk.Frame(self, padding=10, style="TFrame")
        cadre_tableau.pack(fill=tk.BOTH, expand=True)

        style = ttk.Style()
        style.configure(
            "Stats.Treeview",
            background="#0b1020",
            fieldbackground="#0b1020",
            foreground="#e5e7eb",
            bordercolor="#0b1020",
            borderwidth=0,
        )
        style.configure(
            "Stats.Treeview.Heading",
            background="#0b1020",
            foreground="#e5e7eb",
            relief="flat"
        )
        style.map(
            "Stats.Treeview",
            background=[("selected", "#111827")],
            foreground=[("selected", "#e5e7eb")]
        )

        colonnes = ("joueur", "victoires", "defaites", "coups", "precision")
        self.tableau = ttk.Treeview(
            cadre_tableau,
            columns=colonnes,
            show="headings",
            height=12,
            style="Stats.Treeview"
        )
        self.tableau.heading("joueur", text="Joueur")
        self.tableau.heading("victoires", text="Victoires")
        self.tableau.heading("defaites", text="Defaites")
        self.tableau.heading("coups", text="Coups joues")
        self.tableau.heading("precision", text="Precision")

        self.tableau.column("joueur", width=180, anchor=tk.W)
        self.tableau.column("victoires", width=90, anchor=tk.CENTER)
        self.tableau.column("defaites", width=90, anchor=tk.CENTER)
        self.tableau.column("coups", width=110, anchor=tk.CENTER)
        self.tableau.column("precision", width=100, anchor=tk.CENTER)

        scrollbar = ttk.Scrollbar(cadre_tableau, orient=tk.VERTICAL, command=self.tableau.yview)
        self.tableau.configure(yscroll=scrollbar.set)

        self.tableau.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        cadre_tableau.columnconfigure(0, weight=1)
        cadre_tableau.rowconfigure(0, weight=1)

        self.message_aucune_donnee = ttk.Label(
            cadre_tableau,
            text="Aucune statistique disponible pour le moment",
            style="SousTitre.TLabel"
        )

        cadre_boutons = ttk.Frame(self, padding=10, style="TFrame")
        cadre_boutons.pack(pady=10)

        self.img_retour_menu = tk.PhotoImage(file="src/gui/assets/retour_menu.png")
        bouton_retour = ttk.Button(
            cadre_boutons,
            image=self.img_retour_menu,
            style="Image.TButton",
            command=lambda: controller.afficher_page("PageMenu")
        )
        bouton_retour.grid(row=0, column=0, padx=5)

        self.charger_donnees()

    def charger_donnees(self):
        for item in self.tableau.get_children():
            self.tableau.delete(item)

        stats = self.gestionnaire_stats.recuperer_toutes_statistiques()

        if not stats:
            self.message_aucune_donnee.grid(row=1, column=0, columnspan=2, pady=10)
            return

        if self.message_aucune_donnee.winfo_ismapped():
            self.message_aucune_donnee.grid_forget()

        for ligne in stats:
            self.tableau.insert(
                "",
                tk.END,
                values=(
                    ligne.get("joueur", ""),
                    ligne.get("victoires", 0),
                    ligne.get("defaites", 0),
                    ligne.get("coups_joues", 0),
                    f"{ligne.get('taux_precision', 0.0) * 100:.1f}%",
                )
            )

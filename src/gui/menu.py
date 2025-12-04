import math
import tkinter as tk
from tkinter import ttk


class PageMenu(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.configure(bg="#0b1020")

        self.frame_contenu = ttk.Frame(self, style="TFrame")
        self.frame_contenu.place(relx=0.5, rely=0.08, anchor="n")

        self._float_offset = 0.0
        self._float_direction = 1

        self.img_menu_titre = tk.PhotoImage(file="src/gui/assets/menu_titre.png")
        label_menu_titre = tk.Label(
            self.frame_contenu,
            image=self.img_menu_titre,
            bg="#0b1020",
            borderwidth=0,
            highlightthickness=0
        )
        label_menu_titre.pack(pady=(20, 10))

        # --------- Section principale ---------
        frame_modes = ttk.Frame(self, padding=15, style="TFrame")
        frame_modes.pack(pady=10)

        self.img_jouer_ia = tk.PhotoImage(file="src/gui/assets/jouer_ia.png")
        bouton_jouer_ia = ttk.Button(
            self.frame_contenu,
            image=self.img_jouer_ia,
            style="Image.TButton",
            command=lambda: controller.afficher_page("PageChoixIA")
        )
        bouton_jouer_ia.pack(pady=5)

        self.img_multijoueur = tk.PhotoImage(file="src/gui/assets/multijoueur.png")
        bouton_multi = ttk.Button(
            self.frame_contenu,
            image=self.img_multijoueur,
            style="Image.TButton",
            command=lambda: controller.afficher_page("PageConnectionMulti")
        )
        bouton_multi.pack(pady=5)

        self.img_stats = tk.PhotoImage(file="src/gui/assets/statistiques.png")
        bouton_stats = ttk.Button(
            self.frame_contenu,
            image=self.img_stats,
            style="Image.TButton",
            command=self._stats_plus_tard
        )
        bouton_stats.pack(pady=5)

        self.img_quitter = tk.PhotoImage(file="src/gui/assets/quitter.png")
        bouton_quitter = ttk.Button(
            self.frame_contenu,
            image=self.img_quitter,
            style="Image.TButton",
            command=controller.destroy
        )
        bouton_quitter.pack(pady=40)

        self._demarrer_flottement()

    def _stats_plus_tard(self):
        print("Statistiques pas encore implementees.")

    def _demarrer_flottement(self):
        amplitude = 0.01
        vitesse = 0.0005

        self._float_offset += self._float_direction * vitesse

        if self._float_offset > amplitude:
            self._float_direction = -1
        elif self._float_offset < -amplitude:
            self._float_direction = 1

        base_rely = 0.08
        self.frame_contenu.place_configure(rely=base_rely + self._float_offset)

        self.after(20, self._demarrer_flottement)

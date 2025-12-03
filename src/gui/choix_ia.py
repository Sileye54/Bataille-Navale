import tkinter as tk
from tkinter import ttk


class PageChoixIA(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.configure(bg="#0b1020")

        self.frame_contenu = ttk.Frame(self, style="TFrame")
        self.frame_contenu.place(relx=0.5, rely=0.08, anchor="n")

        self._float_offset = 0.0
        self._float_direction = 1

        self.img_choix_ia_titre = tk.PhotoImage(file="src/gui/assets/choix_difficulte.png")
        label_choix_ia_titre = tk.Label(
            self.frame_contenu,
            image=self.img_choix_ia_titre,
            bg="#0b1020",
            borderwidth=0,
            highlightthickness=0
        )
        label_choix_ia_titre.pack(pady=(40, 20))

        frame_ia = ttk.Frame(self, padding=15, style="TFrame")
        frame_ia.pack(pady=10)

        self.img_ia_debutant = tk.PhotoImage(file="src/gui/assets/ia_debutant.png")
        bouton_ia_debutant = ttk.Button(
            self.frame_contenu,
            image=self.img_ia_debutant,
            style="Image.TButton",
            command=lambda: controller.demarrer_partie_ia("Débutant")
        )
        bouton_ia_debutant.pack(pady=5)

        self.img_ia_avance = tk.PhotoImage(file="src/gui/assets/ia_avancee.png")
        bouton_ia_avance = ttk.Button(
            self.frame_contenu,
            image=self.img_ia_avance,
            style="Image.TButton",
            command=lambda: controller.demarrer_partie_ia("Avancée")
        )
        bouton_ia_avance.pack(pady=5)

        self.img_retour_menu = tk.PhotoImage(file="src/gui/assets/retour_menu.png")
        bouton_retour = ttk.Button(
            self.frame_contenu,
            image=self.img_retour_menu,
            style="Image.TButton",
            command=lambda: controller.afficher_page("PageMenu")
        )
        bouton_retour.pack(pady=30)

        self._demarrer_flottement()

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

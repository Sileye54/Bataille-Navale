import tkinter as tk
from tkinter import ttk


class PageAttente(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.configure(bg="#0b1020")

        # Frame qui prend toute la page et qui va flotter
        self.frame_contenu = tk.Frame(self, bg="#0b1020")
        self.frame_contenu.place(
            relx=0.5,
            rely=0.5,
            anchor="center",
            relwidth=1,
            relheight=1
        )

        self._float_offset = 0.0
        self._float_direction = 1

        # === Background bateau/vague DANS le frame qui flotte ===
        self.img_background = tk.PhotoImage(
            file="src/gui/assets/background.png"
        )
        background_label = tk.Label(
            self.frame_contenu,
            image=self.img_background,
            bg="#0b1020",
            borderwidth=0,
            highlightthickness=0,
        )
        # Collé en bas du frame (donc il flottera aussi)
        background_label.place(relx=0.5, rely=1.0, anchor="s")

        # === Texte "EN ATTENTE D'UN ADVERSAIRE..." ===
        self.img_attente = tk.PhotoImage(
            file="src/gui/assets/attente.png"
        )
        label_attente = tk.Label(
            self.frame_contenu,
            image=self.img_attente,
            bg="#0b1020",
            borderwidth=0,
            highlightthickness=0,
        )
        label_attente.place(relx=0.5, rely=0.2, anchor="n")

        # === Bouton MENU ===
        self.img_retour_menu = tk.PhotoImage(
            file="src/gui/assets/retour_menu.png"
        )
        bouton_retour = ttk.Button(
            self.frame_contenu,
            image=self.img_retour_menu,
            style="Image.TButton",
            command=lambda: controller.afficher_page("PageMenu"),
        )
        bouton_retour.place(relx=0.5, rely=0.5, anchor="n")

        self._demarrer_flottement()

    def _demarrer_flottement(self):
        """Léger flottement vertical de tout le contenu (texte + bouton + background)."""
        amplitude = 0.01
        vitesse = 0.0005

        self._float_offset += self._float_direction * vitesse

        if self._float_offset > amplitude:
            self._float_direction = -1
        elif self._float_offset < -amplitude:
            self._float_direction = 1

        base_rely = 0.5  # centre de la fenêtre
        self.frame_contenu.place_configure(rely=base_rely + self._float_offset)

        self.after(20, self._demarrer_flottement)

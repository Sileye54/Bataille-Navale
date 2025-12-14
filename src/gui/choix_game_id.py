import math
import tkinter as tk
from tkinter import ttk

from equipe4_inf5153_a2025_projet.Reseau.Client import Client

class PageGameID(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.configure(bg="#0b1020")

        self.frame_contenu = ttk.Frame(self, style="TFrame")
        self.frame_contenu.place(relx=0.5, rely=0.08, anchor="n")

        frame_modes = ttk.Frame(self, padding=15, style="TFrame")
        frame_modes.pack(pady=10)

        self.img_titre_nom = tk.PhotoImage(
            file="src/gui/assets/entrez_id.png"
        )
        label_titre = tk.Label(
            self.frame_contenu,
            image=self.img_titre_nom,
            bg="#0b1020",
            borderwidth=0,
            highlightthickness=0
        )
        label_titre.pack(pady=(40, 40))

        # === Champ de saisie du nom d'utilisateur ===
        self.img_input = tk.PhotoImage(
            file="src/gui/assets/input_nom.png"
        )

        label_image_input = tk.Label(
            self.frame_contenu,
            image=self.img_input,
            bg="#bdc2c6",
            borderwidth=0,
            highlightthickness=0
        )
        label_image_input.pack(pady=(0, 30))


        self.var_nom = tk.StringVar()

        entry_nom = tk.Entry(
            self.frame_contenu,
            textvariable=self.var_nom,
            font=("Consolas", 16),
            fg="white",
            bg="#bdc2c6",
            border=0,
            highlightthickness=0,
            insertbackground="white",
            justify="center"
        )

        entry_nom.place(
            in_=label_image_input,
            relx=0.5,
            rely=0.5,
            anchor="center",
            width=250,
            height=25
        )

        entry_nom.focus_set()
        self.img_bouton_valider = tk.PhotoImage(file="src/gui/assets/continuer.png")
        bouton_valider = ttk.Button(
            self.frame_contenu,
            image=self.img_bouton_valider,
            style="Image.TButton",
            command=self._valider_game_id)
        bouton_valider.pack(pady=10)

        self.img_retour_menu = tk.PhotoImage(file="src/gui/assets/retour_menu.png")
        bouton_retour = ttk.Button(
            self.frame_contenu,
            image=self.img_retour_menu,
            style="Image.TButton",
            command=lambda: controller.afficher_page("PageMenu")
        )
        bouton_retour.pack(pady=30)

        self._float_offset = 0.0
        self._float_direction = 1

        self._demarrer_flottement()

    # demande l'utilisateur d'inscrire le id de la partie à regarder
    def _valider_game_id(self):
        game_id = self.var_nom.get().strip()
        if not game_id:
            return
        
        self.controller.afficher_page("PageAttente")

        # initialisation du client, connection au serveur
        # set la fonction d'écoute
        self.controller.client = Client()
        self.controller.client.set_transfer(self._process_server_message)
        self.controller.client.connection_serveur()
        self.controller.client.rejoindre_spectateur(int(game_id))

    # fonction d'écoute continue pour attendre confirmation du serveur au mode spectateur
    def _process_server_message(self, message):
        if message.get("type") == "SPECTATING_OK":
            page = self.controller.pages["PageSpectate"]
            page.init_client(self.controller.client)
            self.controller.phase = "spectating"
            self.controller.afficher_page("PageSpectate")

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

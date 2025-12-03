import tkinter as tk
from tkinter import ttk

NB_LIGNES = 10
NB_COLONNES = 10
TAILLE_CASE = 40


class PageJeu(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.configure(bg="#0b1020")

        frame_top = ttk.Frame(self, padding=10)
        frame_top.pack(side=tk.TOP, fill=tk.X)

        self.img_mode_debutant = tk.PhotoImage(
            file="src/gui/assets/debutant_ingame.png"
        )
        self.img_mode_avancee = tk.PhotoImage(
            file="src/gui/assets/avancee_ingame.png"
        )
        self.img_mode_multi = tk.PhotoImage(
            file="src/gui/assets/multi_ingame.png"
        )

        self.label_mode = ttk.Label(
            frame_top,
            text="",
            style="SousTitre.TLabel"
        )
        self.label_mode.pack(side=tk.LEFT)

        self.img_retour_menu = tk.PhotoImage(file="src/gui/assets/retour_menu.png")
        bouton_retour = ttk.Button(
            frame_top,
            image=self.img_retour_menu,
            style="Image.TButton",
            command=lambda: controller.afficher_page("PageMenu")
        )
        bouton_retour.pack(side=tk.RIGHT)

        self.img_cadre_plateau = tk.PhotoImage(
            file="src/gui/assets/plateau_cadre.png"
        )
        self.cadre_w = self.img_cadre_plateau.width()
        self.cadre_h = self.img_cadre_plateau.height()

        self.grille_w = NB_COLONNES * TAILLE_CASE
        self.grille_h = NB_LIGNES * TAILLE_CASE

        self.offset_x = (self.cadre_w - self.grille_w) // 2
        self.offset_y = (self.cadre_h - self.grille_h) // 2

        frame_plateaux = ttk.Frame(self, padding=10)
        frame_plateaux.pack(fill=tk.BOTH, expand=True)

        # ================== PLATEAU JOUEUR ==================
        plateau_joueur_container = ttk.Frame(frame_plateaux, padding=10)
        plateau_joueur_container.pack(
            side=tk.LEFT, expand=True, fill=tk.BOTH, padx=10, pady=10
        )

        self.img_plateau_joueur = tk.PhotoImage(
            file="src/gui/assets/plateau_joueur.png"
        )
        label_plateau_joueur = tk.Label(
            plateau_joueur_container,
            image=self.img_plateau_joueur,
            bg="#0b1020",
            borderwidth=0,
            highlightthickness=0
        )
        label_plateau_joueur.pack(pady=(0, 5))

        cadre_canvas_joueur = tk.Canvas(
            plateau_joueur_container,
            width=self.cadre_w,
            height=self.cadre_h,
            bg="#0b1020",
            highlightthickness=0,
            borderwidth=0
        )
        cadre_canvas_joueur.pack()

        cadre_canvas_joueur.create_image(
            self.cadre_w // 2,
            self.cadre_h // 2,
            image=self.img_cadre_plateau
        )

        self.canvas_joueur = tk.Canvas(
            cadre_canvas_joueur,
            width=self.grille_w,
            height=self.grille_h,
            bg="#0f172a",
            highlightthickness=0,
            borderwidth=0
        )

        cadre_canvas_joueur.create_window(
            self.offset_x + self.grille_w // 2,
            self.offset_y + self.grille_h // 2,
            window=self.canvas_joueur
        )
        self._dessiner_grille(self.canvas_joueur)

        # ================== PLATEAU ADVERSE ==================
        plateau_adv_container = ttk.Frame(frame_plateaux, padding=10)
        plateau_adv_container.pack(
            side=tk.RIGHT, expand=True, fill=tk.BOTH, padx=10, pady=10
        )

        self.img_plateau_adv = tk.PhotoImage(
            file="src/gui/assets/plateau_adverse.png"
        )
        label_plateau_adv = tk.Label(
            plateau_adv_container,
            image=self.img_plateau_adv,
            bg="#0b1020",
            borderwidth=0,
            highlightthickness=0
        )
        label_plateau_adv.pack(pady=(0, 5))

        cadre_canvas_adv = tk.Canvas(
            plateau_adv_container,
            width=self.cadre_w,
            height=self.cadre_h,
            bg="#0b1020",
            highlightthickness=0,
            borderwidth=0
        )
        cadre_canvas_adv.pack()

        cadre_canvas_adv.create_image(
            self.cadre_w // 2,
            self.cadre_h // 2,
            image=self.img_cadre_plateau
        )

        self.canvas_adversaire = tk.Canvas(
            cadre_canvas_adv,
            width=self.grille_w,
            height=self.grille_h,
            bg="#0f172a",
            highlightthickness=0,
            borderwidth=0
        )
        cadre_canvas_adv.create_window(
            self.offset_x + self.grille_w // 2,
            self.offset_y + self.grille_h // 2,
            window=self.canvas_adversaire
        )
        self._dessiner_grille(self.canvas_adversaire)

    def maj_entete_mode(self, texte: str):
        t = texte.lower()
        if "débutant" in t or "debutant" in t:
            img = self.img_mode_debutant
        elif "avancée" in t or "avancee" in t:
            img = self.img_mode_avancee
        elif "multijoueur" in t:
            img = self.img_mode_multi
        else:
            self.label_mode.config(image="", text=texte)
            return

        self.label_mode.config(image=img, text="")
        self.label_mode.image = img

    def _dessiner_grille(self, canvas: tk.Canvas):
        largeur = NB_COLONNES * TAILLE_CASE
        hauteur = NB_LIGNES * TAILLE_CASE
        for col in range(NB_COLONNES + 1):
            x = col * TAILLE_CASE
            canvas.create_line(x, 0, x, hauteur, fill="#64748b")
        for lig in range(NB_LIGNES + 1):
            y = lig * TAILLE_CASE
            canvas.create_line(0, y, largeur, y, fill="#64748b")

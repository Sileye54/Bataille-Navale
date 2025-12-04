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
        self.canvas_joueur.bind("<Button-1>", self._on_click_plateau_joueur)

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
        self.canvas_adversaire.bind("<Button-1>", self._on_click_plateau_adversaire)

        # ================== ÉTAT DU PLACEMENT ==================
        # Grille logique du joueur (None = vide, sinon nom du navire)
        self.grille_joueur = [
            [None for _ in range(NB_COLONNES)]
            for _ in range(NB_LIGNES)
        ]

        # Liste des navires à placer : (nom, longueur)
        self.navires_a_placer = [
            ("Porte-avion", 5),
            ("Croiseur", 4),
            ("Contre-torpilleurs", 3),
            ("Sous-marin", 3),
            ("Torpilleur", 2),
        ]
        self.index_navire_courant = 0
        self.orientation_navire = "horizontal"  # pour plus tard si tu veux vertical

        # Label d’instruction en bas de la page
        self.label_instruction = ttk.Label(
            self,
            text="",
            style="SousTitre.TLabel"
        )
        self.label_instruction.pack(side=tk.BOTTOM, pady=10)

        # Bind des clics sur les deux plateaux
        self.canvas_joueur.bind("<Button-1>", self._on_click_plateau_joueur)
        self.canvas_adversaire.bind("<Button-1>", self._on_click_plateau_adversaire)

        self.bind_all("<Key-r>", self._on_toggle_orientation)

        self._maj_instruction_placement()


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

    def _coord_case_depuis_event(self, event):
        """Convertit la position du clic (en pixels) en coordonnées de case (x, y)."""
        col = event.x // TAILLE_CASE
        lig = event.y // TAILLE_CASE

        if col < 0 or col >= NB_COLONNES or lig < 0 or lig >= NB_LIGNES:
            return None

        return col, lig
    def _on_click_plateau_joueur(self, event):
        """Clic sur le plateau du joueur : placement des navires."""
        if getattr(self.controller, "phase", None) != "placement":
            return

        coord = self._coord_case_depuis_event(event)
        if coord is None:
            return

        x, y = coord

        if self.index_navire_courant >= len(self.navires_a_placer):
            return

        nom, longueur = self.navires_a_placer[self.index_navire_courant]

        if not self._peut_placer_navire(x, y, longueur, self.orientation_navire):
            print("Placement invalide pour", nom, "à partir de", (x, y))
            return

        self._placer_navire(x, y, longueur, self.orientation_navire, nom)
        self.index_navire_courant += 1
        self._maj_instruction_placement()

    def _on_click_plateau_adversaire(self, event):
        """Clic sur le plateau adverse : tir (phase de tir uniquement)."""
        if getattr(self.controller, "phase", None) != "tir":
            return

        coord = self._coord_case_depuis_event(event)
        if coord is None:
            return

        x, y = coord
        print(f"Tir sur plateau adverse : ({x}, {y})")

    def _peut_placer_navire(self, x, y, longueur, orientation):
        """Vérifie si un navire peut être placé à partir de (x, y)."""
        if orientation == "horizontal":
            if x + longueur > NB_COLONNES:
                return False
            for dx in range(longueur):
                if self.grille_joueur[y][x + dx] is not None:
                    return False
        else:
            if y + longueur > NB_LIGNES:
                return False
            for dy in range(longueur):
                if self.grille_joueur[y + dy][x] is not None:
                    return False
        return True

    def _placer_navire(self, x, y, longueur, orientation, nom_navire):
        """Place le navire dans la grille logique et le dessine sur le plateau joueur."""
        if orientation == "horizontal":
            for dx in range(longueur):
                self.grille_joueur[y][x + dx] = nom_navire
                self._dessiner_case_bateau(self.canvas_joueur, x + dx, y)
        else:
            for dy in range(longueur):
                self.grille_joueur[y + dy][x] = nom_navire
                self._dessiner_case_bateau(self.canvas_joueur, x, y + dy)


    def _dessiner_case_bateau(self, canvas: tk.Canvas, x, y):
        """Dessine une case de bateau (simple rectangle coloré pour l'instant)."""
        x0 = x * TAILLE_CASE
        y0 = y * TAILLE_CASE
        x1 = x0 + TAILLE_CASE
        y1 = y0 + TAILLE_CASE

        canvas.create_rectangle(
            x0, y0, x1, y1,
            fill="#1e293b",
            outline="#e5e7eb"
        )

    def _maj_instruction_placement(self):
        """Met à jour le texte en bas selon l'état du placement / tir."""
        if self.index_navire_courant >= len(self.navires_a_placer):
            self.controller.phase = "tir"
            self.label_instruction.config(
                text="Phase de tir : cliquez sur le plateau adverse pour tirer."
            )
            return

        nom, longueur = self.navires_a_placer[self.index_navire_courant]
        ori = "horizontal" if self.orientation_navire == "horizontal" else "vertical"
        self.label_instruction.config(
            text=(
                f"Placement : {nom} ({longueur} cases) – "
                f"Orientation : {ori} (cliquez sur R pour changer l'orientation)."
            )
        )


    def _on_toggle_orientation(self, event=None):
        """Bascule l'orientation du navire entre horizontal et vertical."""
        if self.orientation_navire == "horizontal":
            self.orientation_navire = "vertical"
        else:
            self.orientation_navire = "horizontal"

        # Met à jour le texte en bas pour rappeler l'orientation
        self._maj_instruction_placement()



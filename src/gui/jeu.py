import tkinter as tk
from tkinter import ttk

from equipe4_inf5153_a2025_projet.Joueur.Joueur import Joueur
from equipe4_inf5153_a2025_projet.Modele.navire import (
    ContreTorpilleur,
    Croiseur,
    PorteAvion,
    SousMarin,
    Torpilleur,
)

NB_LIGNES = 10
NB_COLONNES = 10
TAILLE_CASE = 40


class PageJeu(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.configure(bg="#0b1020")

        # Modele de jeu : reutilise Joueur/Grille/Navire du domaine
        self.joueur = Joueur("Joueur")
        self.adversaire = Joueur("Adversaire")

        self.navires_a_placer = [
            ("Porte-avion", PorteAvion),
            ("Croiseur", Croiseur),
            ("Contre-torpilleur", ContreTorpilleur),
            ("Sous-marin", SousMarin),
            ("Torpilleur", Torpilleur),
        ]
        self.index_navire_courant = 0
        self.orientation_navire = "horizontal"  # bascule avec la touche R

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

        self.img_porte_avion_h = tk.PhotoImage(file="src/gui/assets/porte-avion.png")
        self.img_porte_avion_v = tk.PhotoImage(file="src/gui/assets/porte-avion-vertical.png")
        self.img_croiseur_h = tk.PhotoImage(file="src/gui/assets/croiseur.png")
        self.img_croiseur_v = tk.PhotoImage(file="src/gui/assets/croiseur_v.png")
        self.img_contre_torpilleur_h = tk.PhotoImage(file="src/gui/assets/contre_torpilleurs.png")
        self.img_contre_torpilleur_v = tk.PhotoImage(file="src/gui/assets/contre_torpilleurs_v.png")
        self.img_sous_marin_h = tk.PhotoImage(file="src/gui/assets/sous-marin.png")
        self.img_sous_marin_v = tk.PhotoImage(file="src/gui/assets/sous-marin-v.png")
        self.img_torpilleur_h = tk.PhotoImage(file="src/gui/assets/torpilleur.png")
        self.img_torpilleur_v = tk.PhotoImage(file="src/gui/assets/torpilleur-v.png")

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

        # Label d'instruction en bas de la page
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
        if "debutant" in t:
            img = self.img_mode_debutant
        elif "avancee" in t:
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
        col = event.x // TAILLE_CASE
        lig = event.y // TAILLE_CASE

        if col < 0 or col >= NB_COLONNES or lig < 0 or lig >= NB_LIGNES:
            return None

        return col, lig

    def _positions_pour_navire(self, x, y, longueur, orientation):
        positions = []
        for i in range(longueur):
            cx = x + i if orientation == "horizontal" else x
            cy = y if orientation == "horizontal" else y + i
            positions.append((cx, cy))
        return positions

    def _on_click_plateau_joueur(self, event):
        if getattr(self.controller, "phase", None) != "placement":
            return

        coord = self._coord_case_depuis_event(event)
        if coord is None:
            return

        if self.index_navire_courant >= len(self.navires_a_placer):
            return

        x, y = coord
        nom, navire_cls = self.navires_a_placer[self.index_navire_courant]
        navire = navire_cls()
        positions = self._positions_pour_navire(x, y, navire.taille, self.orientation_navire)

        if any(
            cx < 0 or cy < 0 or cx >= self.joueur.taille_grille or cy >= self.joueur.taille_grille
            for cx, cy in positions
        ):
            print(f"Placement invalide pour {nom} : hors de la grille")
            return

        try:
            self.joueur.placer_navire(navire, positions)
        except ValueError as exc:
            print(f"Placement invalide pour {nom} a partir de {(x, y)} : {exc}")
            return

        self._dessiner_navire(self.canvas_joueur, x, y, self.orientation_navire, navire)
        self.index_navire_courant += 1
        self._maj_instruction_placement()

    def _on_click_plateau_adversaire(self, event):
        if getattr(self.controller, "phase", None) != "tir":
            return

        coord = self._coord_case_depuis_event(event)
        if coord is None:
            return

        x, y = coord
        try:
            resultat = self.adversaire.recevoir_tir((x, y))
            self.joueur.enregistrer_tir((x, y), resultat)
        except ValueError as exc:
            print(f"Tir ignore : {exc}")
            return

        self._dessiner_resultat_tir(self.canvas_adversaire, x, y, resultat)

        if self.adversaire.a_perdu():
            self.label_instruction.config(text="Victoire ! Tous les navires adverses sont coules.")

    def _dessiner_navire(self, canvas: tk.Canvas, x: int, y: int,
                        orientation: str, navire):
        """
        Dessine un navire (image si connue, sinon cases rectangles).
        x, y : coordonnées de CASE (0..9)
        """

        if isinstance(navire, PorteAvion):
            img = self.img_porte_avion_h if orientation == "horizontal" else self.img_porte_avion_v
            self._dessiner_navire_image(canvas, x, y, orientation, img)
            return

        if isinstance(navire, Croiseur):
            img = self.img_croiseur_h if orientation == "horizontal" else self.img_croiseur_v
            self._dessiner_navire_image(canvas, x, y, orientation, img)
            return
        
        if isinstance(navire, ContreTorpilleur):
            img = self.img_contre_torpilleur_h if orientation == "horizontal" else self.img_contre_torpilleur_v
            self._dessiner_navire_image(canvas, x, y, orientation, img)
            return
        
        if isinstance(navire, SousMarin):
            img = self.img_sous_marin_h if orientation == "horizontal" else self.img_sous_marin_v
            self._dessiner_navire_image(canvas, x, y, orientation, img)
            return
        
        if isinstance(navire, Torpilleur):
            img = self.img_torpilleur_h if orientation == "horizontal" else self.img_torpilleur_v
            self._dessiner_navire_image(canvas, x, y, orientation, img)
            return

    def _dessiner_case_bateau(self, canvas: tk.Canvas, x, y):
        x0 = x * TAILLE_CASE
        y0 = y * TAILLE_CASE
        x1 = x0 + TAILLE_CASE
        y1 = y0 + TAILLE_CASE

        canvas.create_rectangle(
            x0, y0, x1, y1,
            fill="#1e293b",
            outline="#e5e7eb"
        )

    def _dessiner_resultat_tir(self, canvas: tk.Canvas, x: int, y: int, resultat: str):
        x0 = x * TAILLE_CASE
        y0 = y * TAILLE_CASE
        x1 = x0 + TAILLE_CASE
        y1 = y0 + TAILLE_CASE

        if resultat == "A_L_EAU":
            fill = "#38bdf8"
        elif resultat == "TOUCHE":
            fill = "#ef4444"
        else:
            fill = "#b91c1c"

        canvas.create_oval(x0 + 10, y0 + 10, x1 - 10, y1 - 10, fill=fill, outline="")

    def _maj_instruction_placement(self):
        if self.index_navire_courant >= len(self.navires_a_placer):
            self.controller.phase = "tir"
            self.label_instruction.config(
                text="Phase de tir : cliquez sur le plateau adverse pour tirer."
            )
            return

        nom, navire_cls = self.navires_a_placer[self.index_navire_courant]
        longueur = navire_cls().taille
        ori = "horizontal" if self.orientation_navire == "horizontal" else "vertical"
        self.label_instruction.config(
            text=(
                f"Placement : {nom} ({longueur} cases) - "
                f"Orientation : {ori} (cliquez sur R pour changer l'orientation)."
            )
        )

    def _on_toggle_orientation(self, event=None):
        if self.orientation_navire == "horizontal":
            self.orientation_navire = "vertical"
        else:
            self.orientation_navire = "horizontal"

        self._maj_instruction_placement()

    def _dessiner_navire_image(self, canvas: tk.Canvas, x: int, y: int,
                               orientation: str, image: tk.PhotoImage):

        x0 = x * TAILLE_CASE
        y0 = y * TAILLE_CASE

        canvas.create_image(
            x0,
            y0,
            image=image,
            anchor="nw"
        )

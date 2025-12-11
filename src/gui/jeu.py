import tkinter as tk
from tkinter import ttk

from equipe4_inf5153_a2025_projet.Controleur.ControleurPartie import ControleurPartie
from equipe4_inf5153_a2025_projet.Joueur.AdversaireIA import AdversaireIA
from equipe4_inf5153_a2025_projet.Joueur.JoueurHumain import JoueurHumain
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

        self.strategie_ia = "debutant"
        self.joueur = JoueurHumain("Joueur")
        self.adversaire = AdversaireIA("IA", strategie=self.strategie_ia)
        self.controleur_partie = ControleurPartie(self.joueur, self.adversaire)
        self.controleur_tour = None 

        self.navires_a_placer = [
            ("Porte-avion", PorteAvion),
            ("Croiseur", Croiseur),
            ("Contre-torpilleur", ContreTorpilleur),
            ("Sous-marin", SousMarin),  
            ("Torpilleur", Torpilleur),
        ]
        self.index_navire_courant = 0
        self.orientation_navire = "horizontal"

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

        self.img_recommencer = tk.PhotoImage(file="src/gui/assets/recommencer.png")
        bouton_recommencer = ttk.Button(
            frame_top,
            image=self.img_recommencer,
            style="Image.TButton",
            command=self._recommencer_partie
        )
        bouton_recommencer.pack(side=tk.RIGHT, padx=(0, 10))




        # Animation frames
        self.frames_splash = [
            tk.PhotoImage(file="src/gui/assets/splash.gif", format=f"gif -index {i}")
            for i in range(50)
        ]
        self.frames_explosion = [
            tk.PhotoImage(file="src/gui/assets/explosion.gif", format=f"gif -index {i}")
            for i in range(24)
        ]
        self.frames_eau = [
            tk.PhotoImage(file="src/gui/assets/eau.gif", format=f"gif -index {i}")
            for i in range(38)
        ]
        self.frames_feu = [
            tk.PhotoImage(file="src/gui/assets/feu.gif", format=f"gif -index {i}")
            for i in range(24)
        ]


        # Images des navires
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

        self.label_instruction = ttk.Label(
            self,
            text="",
            style="SousTitre.TLabel"
        )
        self.label_instruction.pack(side=tk.BOTTOM, pady=10)

        self.canvas_joueur.bind("<Button-1>", self._on_click_plateau_joueur)
        self.canvas_adversaire.bind("<Button-1>", self._on_click_plateau_adversaire)
        self.controller.bind("<r>", self._on_toggle_orientation)
        self.controller.bind("<R>", self._on_toggle_orientation)


        self._maj_instruction_placement()

    def _preparer_adversaire(self):
        """Place une flotte par defaut pour l'adversaire si absent."""
        if not self.adversaire.grille.navires:
            self.adversaire.preparer_navires_defaut()

    def maj_entete_mode(self, texte: str):
        t = texte.lower()
        if "débutant" in t:
            img = self.img_mode_debutant
        elif "avancée" in t:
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

        if self.index_navire_courant >= len(self.navires_a_placer):
            self._preparer_adversaire()
            self.controleur_partie.initialiser()
            self.controleur_tour = self.controleur_partie.controleurTour

    def _on_click_plateau_adversaire(self, event):
        if getattr(self.controller, "phase", None) != "tir":
            return

        coord = self._coord_case_depuis_event(event)
        if coord is None or self.controleur_tour is None:
            return

        x, y = coord
        try:
            resultat = self.controleur_tour.effectuer_tir_joueur((x, y))
        except (ValueError, RuntimeError) as exc:
            print(f"Tir ignore : {exc}")
            return

        self._dessiner_resultat_tir(self.canvas_adversaire, x, y, resultat)

        if self.controleur_partie.verifierConditionVictoire():
            self.label_instruction.config(text="Victoire ! Tous les navires adverses sont coules.")
            return

        self._tir_adversaire_auto()

    def _tir_adversaire_auto(self):
        """Declenche le tour de l'adversaire via le controleur."""
        if self.controleur_tour is None:
            return
        try:
            position, resultat = self.controleur_tour.traiter_tir_adversaire()
        except (ValueError, RuntimeError) as exc:
            print(f"Tir adverse ignore : {exc}")
            return

        x, y = position
        self._dessiner_resultat_tir(self.canvas_joueur, x, y, resultat)

        if self.controleur_partie.verifierConditionVictoire():
            self.label_instruction.config(text="Defaite... Tous vos navires sont coules.")

    def _dessiner_navire(self, canvas: tk.Canvas, x: int, y: int, orientation: str, navire):
        """Dessine un navire pose (image si disponible)."""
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

    def _dessiner_resultat_tir(self, canvas: tk.Canvas, x: int, y: int, resultat: str):
        x0 = x * TAILLE_CASE
        y0 = y * TAILLE_CASE
        x1 = x0 + TAILLE_CASE
        y1 = y0 + TAILLE_CASE

        cx = (x0 + x1) // 2
        cy = (y0 + y1) // 2 - 5  # petit offset vers le haut

        if resultat == "A_L_EAU":
            # 1) animation de splash, puis
            # 2) quand elle est finie, eau animée en boucle
            self._jouer_animation(
                canvas,
                self.frames_splash,
                cx, cy,
                on_finish=lambda: self._jouer_animation_infini(
                    canvas, self.frames_eau, cx, cy
                )
            )

        elif resultat in ("TOUCHE", "COULE"):
            # 1) explosion courte
            # 2) à la fin, feu qui brûle en boucle
            self._jouer_animation(
                canvas,
                self.frames_explosion,
                cx, cy,
                on_finish=lambda: self._jouer_animation_infini(
                    canvas, self.frames_feu, cx, cy
                )
        )



    def set_difficulte_ia(self, difficulte: str):
        """Configure la strategie de l'IA selon la difficulte choisie."""
        if "avan" in difficulte.lower():
            self.strategie_ia = "avance"
        else:
            self.strategie_ia = "debutant"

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
        """
        Dessine un navire complet (image) sur la grille a partir de la case (x, y).
        """
        x0 = x * TAILLE_CASE
        y0 = y * TAILLE_CASE

        canvas.create_image(
            x0,
            y0,
            image=image,
            anchor="nw"
        )

    def _jouer_animation(self, canvas: tk.Canvas, frames, cx: int, cy: int,
                         delay_ms: int = 60, on_finish=None):
        """
        Joue une petite animation (liste de frames PhotoImage) au centre (cx, cy)
        sur le canvas donné, puis s'efface à la fin.
        Si on_finish est fourni, il est appelé à la fin de l'animation.
        """
        if not frames:
            if on_finish is not None:
                on_finish()
            return

        item_id = canvas.create_image(cx, cy, image=frames[0])

        def _step(i: int):
            if i >= len(frames):
                # Fin d'animation → on retire l'image
                canvas.delete(item_id)
                # Puis on déclenche éventuellement la suite
                if on_finish is not None:
                    on_finish()
                return

            canvas.itemconfig(item_id, image=frames[i])
            canvas.after(delay_ms, lambda: _step(i + 1))

        canvas.after(delay_ms, lambda: _step(1))

    def _jouer_animation_infini(self, canvas, frames, cx, cy, delay_ms=80):
        """
        Joue une animation en boucle infinie à partir d'une liste de frames GIF.
        """
        if not frames:
            return

        item_id = canvas.create_image(cx, cy, image=frames[0])

        def _step(i):
            canvas.itemconfig(item_id, image=frames[i])
            next_i = (i + 1) % len(frames)
            canvas.after(delay_ms, lambda: _step(next_i))

        canvas.after(delay_ms, lambda: _step(1))

    def _recommencer_partie(self):
        """Réinitialise complètement la partie (modèle + affichage)."""

        self.joueur = JoueurHumain("Joueur")
        self.adversaire = AdversaireIA("IA", strategie=self.strategie_ia)
        self.controleur_partie = ControleurPartie(self.joueur, self.adversaire)
        self.controleur_tour = None

        self.navires_a_placer = [
            ("Porte-avion", PorteAvion),
            ("Croiseur", Croiseur),
            ("Contre-torpilleur", ContreTorpilleur),
            ("Sous-marin", SousMarin),
            ("Torpilleur", Torpilleur),
        ]
        self.index_navire_courant = 0
        self.orientation_navire = "horizontal"
        self.controller.phase = "placement"

        self.canvas_joueur.delete("all")
        self.canvas_adversaire.delete("all")

        self._dessiner_grille(self.canvas_joueur)
        self._dessiner_grille(self.canvas_adversaire)

        self._maj_instruction_placement()

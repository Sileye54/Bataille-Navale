import tkinter as tk
from tkinter import ttk

from equipe4_inf5153_a2025_projet.Controleur.ControleurPartie import ControleurPartie
from equipe4_inf5153_a2025_projet.Reseau.Client import Client
from equipe4_inf5153_a2025_projet.Joueur.JoueurHumain import JoueurHumain
from equipe4_inf5153_a2025_projet.Joueur.AdversaireHumain import AdversaireHumain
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

class PageSpectate(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.configure(bg="#0b1020")
        self.client = None

        self.joueur = None
        self.adversaire = None
        self.tour = 0
        self.controleur_partie = ControleurPartie(self.joueur, self.adversaire)
        self.controleur_tour = None

        # handlers pour écoute du client / serveur
        self.response_handlers = {
            "GET_NAMES": self.on_get_names,
            "PLACE_SHIP": self.on_place_ship,
            "RESULT": self.on_result,
            "GAME_OVER": self.on_game_over,
        }

        self.navires_a_placer = [
            ("Porte-avion", PorteAvion),
            ("Croiseur", Croiseur),
            ("Contre-torpilleur", ContreTorpilleur),
            ("Sous-marin", SousMarin),
            ("Torpilleur", Torpilleur),
        ]

        self._load_images()
        self._create_ui()

        self.controller.phase = "spectating"

    def init_client(self, client: Client):
        self.client = client
        self.client.set_transfer(self._process_response)
        self.client.request_names()

    def _load_images(self):
        self.img_cadre_plateau = tk.PhotoImage(file="src/gui/assets/plateau_cadre.png")
        self.cadre_w = self.img_cadre_plateau.width()
        self.cadre_h = self.img_cadre_plateau.height()

        self.grille_w = NB_COLONNES * TAILLE_CASE
        self.grille_h = NB_LIGNES * TAILLE_CASE

        self.offset_x = (self.cadre_w - self.grille_w) // 2
        self.offset_y = (self.cadre_h - self.grille_h) // 2

        self.img_plateau_joueur = tk.PhotoImage(file="src/gui/assets/plateau_joueur.png")
        self.img_plateau_adv = tk.PhotoImage(file="src/gui/assets/plateau_adverse.png")
        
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
        
        frame_top = ttk.Frame(self, padding=10)
        frame_top.pack(side=tk.TOP, fill=tk.X)
        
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
            command=self.quitter_spectate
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

    def _create_ui(self):
        frame_plateaux = ttk.Frame(self, padding=10)
        frame_plateaux.pack(fill=tk.BOTH, expand=True)
        
        self.label_instruction = tk.Label(self, text="", bg="#0b1020", fg="white")
        self.label_instruction.pack(pady=5)

        # === Player board ===
        plateau_joueur_container = ttk.Frame(frame_plateaux, padding=10)
        plateau_joueur_container.pack(side=tk.LEFT, expand=True, fill=tk.BOTH, padx=10, pady=10)

        cadre_canvas_joueur = tk.Canvas(
            plateau_joueur_container,
            width=self.cadre_w,
            height=self.cadre_h,
            bg="#0b1020",
            highlightthickness=0,
            borderwidth=0
        )
        cadre_canvas_joueur.pack()
        cadre_canvas_joueur.create_image(self.cadre_w // 2, self.cadre_h // 2, image=self.img_cadre_plateau)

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

        # === Opponent board ===
        plateau_adv_container = ttk.Frame(frame_plateaux, padding=10)
        plateau_adv_container.pack(side=tk.RIGHT, expand=True, fill=tk.BOTH, padx=10, pady=10)

        cadre_canvas_adv = tk.Canvas(
            plateau_adv_container,
            width=self.cadre_w,
            height=self.cadre_h,
            bg="#0b1020",
            highlightthickness=0,
            borderwidth=0
        )
        cadre_canvas_adv.pack()
        cadre_canvas_adv.create_image(self.cadre_w // 2, self.cadre_h // 2, image=self.img_cadre_plateau)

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

    def _dessiner_grille(self, canvas: tk.Canvas):
        for col in range(NB_COLONNES + 1):
            x = col * TAILLE_CASE
            canvas.create_line(x, 0, x, NB_LIGNES * TAILLE_CASE, fill="#64748b")
        for lig in range(NB_LIGNES + 1):
            y = lig * TAILLE_CASE
            canvas.create_line(0, y, NB_COLONNES * TAILLE_CASE, y, fill="#64748b")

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
        if not frames:
            return

        item_id = canvas.create_image(cx, cy, image=frames[0])

        def _step(i):
            canvas.itemconfig(item_id, image=frames[i])
            canvas.after(delay_ms, lambda: _step((i + 1) % len(frames)))

        canvas.after(delay_ms, lambda: _step(1))
        
    # notifier le serveur lors du quittage du mode spectateur
    def quitter_spectate(self):
        self.client.arreter_spectate()
        self.controller.afficher_page("PageMenu")
        
    # fonction d'écoute continue du client
    def _process_response(self, response):
        action = response.get("type")
        data = response.get("data", {})
    
        handler = self.response_handlers.get(action)
        if handler:
            handler(data)
        else:
            print(f"[SPECTATE] Message inconnu : {response}")
    
    # initialise les deux joueurs avec leur nom correspondant
    def on_get_names(self, data):
        self.joueur = JoueurHumain(data["player1"])
        self.adversaire = AdversaireHumain(data["player2"])

        self.label_instruction.config(
            text=f"Spectateur — {self.joueur.get_name()} vs {self.adversaire.get_name()}"
        )

    # dessine le navire placé sur le plateau du joueur correspondant
    def on_place_ship(self, data):
        x, y = data["position"]
        orientation = data["orientation"]
        ship_name = data["ship"]
        player_name = data["name"]

        navire_cls = next(
            cls for name, cls in self.navires_a_placer if name == ship_name
        )
        navire = navire_cls()

        if player_name == self.joueur.get_name():
            canvas = self.canvas_joueur
        else:
            canvas = self.canvas_adversaire

        self._dessiner_navire(canvas, x, y, orientation, navire)

    # dessine le résultat d'un tir sur le plateau du joueur correspondant
    def on_result(self, data):
        position = data["position"]
        resultat = data["resultat"]
        from_player = data["opponent"]

        if from_player == self.joueur.get_name():
            canvas = self.canvas_joueur
        else:
            canvas = self.canvas_adversaire

        self.after(
            0,
            self._dessiner_resultat_tir,
            canvas,
            *position,
            resultat
        )

    # affiche le joueur victorieux et termine la partie
    # le spectateur doit retourner au menu pour se déconnecter
    def on_game_over(self, data):
        self.label_instruction.config(
            text=(
                f"Victoire de {self.joueur.get_name()} ! "
                f"Tous les navires de {self.adversaire.get_name()} ont été coulés."
            )
        )

        self.controleur_partie.terminer_partie()
        self.controller.phase = "finished"

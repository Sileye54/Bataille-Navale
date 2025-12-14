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

class PageJeuMulti(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.configure(bg="#0b1020")
        self.client = None
        self.player_name = None
        
        self.joueur = JoueurHumain()
        self.adversaire = AdversaireHumain()
        self.controleur_partie = ControleurPartie(self.joueur, self.adversaire)
        self.controleur_tour = None
        
        # handlers pour reponses du serveur
        self.response_handlers = {
            "SHOOT": self.on_shoot,
            "START": self.on_start,
            "RESULT": self.on_result,
            "GAME_OVER": self.on_game_over,
            "OPPONENT_LEFT": self.on_opponent_left,
            "YOUR_TURN": self.on_your_turn,
        }

        self.navires_a_placer = [
            ("Porte-avion", PorteAvion),
            ("Croiseur", Croiseur),
            ("Contre-torpilleur", ContreTorpilleur),
            ("Sous-marin", SousMarin),
            ("Torpilleur", Torpilleur),
        ]
        self.index_navire_courant = 0
        self.orientation_navire = "horizontal"

        self._load_images()
        self._create_ui()

        self.controller.phase = "placement"

    # initialisation du nom de joueur lors de la page précédente (choix du nom d'utilisateur)
    def init_player_name(self, name):
        self.joueur.set_name(name)
        self.player_name = name
        

    # initialisation du client et setter de la fonction d'écoute de cette page au client
    def init_client(self, client: Client):
        self.client = client
        self.client.set_transfer(self._process_response)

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
            command=self._quitter_partie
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

        self.label_instruction = tk.Label(self, text="Placez vos navires", bg="#0b1020", fg="white")
        self.label_instruction.pack(pady=5)

        # === Player board ===
        plateau_joueur_container = ttk.Frame(frame_plateaux, padding=10)
        plateau_joueur_container.pack(side=tk.LEFT, expand=True, fill=tk.BOTH, padx=10, pady=10)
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
        self.canvas_joueur.bind("<Button-1>", self._on_click_plateau_joueur)

        # === Opponent board ===
        plateau_adv_container = ttk.Frame(frame_plateaux, padding=10)
        plateau_adv_container.pack(side=tk.RIGHT, expand=True, fill=tk.BOTH, padx=10, pady=10)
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
        self.canvas_adversaire.bind("<Button-1>", self._on_click_plateau_adversaire)
        self.bind_all("<Key-r>", self._on_toggle_orientation)

    def _dessiner_grille(self, canvas: tk.Canvas):
        for col in range(NB_COLONNES + 1):
            x = col * TAILLE_CASE
            canvas.create_line(x, 0, x, NB_LIGNES * TAILLE_CASE, fill="#64748b")
        for lig in range(NB_LIGNES + 1):
            y = lig * TAILLE_CASE
            canvas.create_line(0, y, NB_COLONNES * TAILLE_CASE, y, fill="#64748b")

    def _coord_case_depuis_event(self, event):
        col = event.x // TAILLE_CASE
        lig = event.y // TAILLE_CASE
        if 0 <= col < NB_COLONNES and 0 <= lig < NB_LIGNES:
            return col, lig
        return None

    def _on_click_plateau_joueur(self, event):
        if self.controller.phase != "placement":
            return

        coord = self._coord_case_depuis_event(event)
        if coord is None:
            return

        if self.index_navire_courant >= len(self.navires_a_placer):
            return

        x, y = coord
        nom, navire_cls = self.navires_a_placer[self.index_navire_courant]
        navire = navire_cls()
        positions = [(x+i, y) if self.orientation_navire=="horizontal" else (x, y+i) for i in range(navire.taille)]

        if any(cx<0 or cy<0 or cx>=NB_COLONNES or cy>=NB_LIGNES for cx, cy in positions):
            print(f"Placement invalide pour {nom}")
            return

        try:
            self.joueur.placer_navire(navire, positions)
        except ValueError as exc:
            print(f"Placement invalide pour {nom}: {exc}")
            return

        # dessine un navire sur son plateau, puis envoi du navire pour les spectateurs
        self._dessiner_navire(self.canvas_joueur, x, y, self.orientation_navire, navire)
        self.index_navire_courant += 1
        self.client.placer_navire(nom, coord, self.orientation_navire, self.player_name)

        if self.index_navire_courant >= len(self.navires_a_placer):
            # joueur est prêt à jouer, notifier le serveur
            self.controller.phase = "waiting"
            self.client.pret_a_jouer()

    def _on_click_plateau_adversaire(self, event):
        if self.controller.phase != "tir" or self.controleur_partie.partie_terminee():
            return

        coord = self._coord_case_depuis_event(event)
        if coord is None or self.controleur_tour is None:
            return

        x, y = coord
        try:
            # enregistrement d'un tir pour uniquement le joueur
            self.controleur_tour.tir_contre_humain(tuple[x,y])
            
            # envoi du tir au serveur
            self.client.tir([x, y])
            self.controller.phase = "waiting"
        except Exception as e:
            print(f"Erreur lors du tir: {e}")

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

    def _update_adversaire_tir(self, position, resultat):
        """Update player's board when opponent fires."""
        x, y = position
        if resultat == "A_L_EAU":
            fill = "#38bdf8"
        elif resultat == "TOUCHE":
            fill = "#ef4444"
        else:
            fill = "#b91c1c"
        self.canvas_joueur.create_oval(
            x*TAILLE_CASE + 10, y*TAILLE_CASE + 10,
            x*TAILLE_CASE + TAILLE_CASE - 10, y*TAILLE_CASE + TAILLE_CASE - 10,
            fill=fill, outline=""
    )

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
        if not frames:
            return

        item_id = canvas.create_image(cx, cy, image=frames[0])

        def _step(i):
            canvas.itemconfig(item_id, image=frames[i])
            canvas.after(delay_ms, lambda: _step((i + 1) % len(frames)))

        canvas.after(delay_ms, lambda: _step(1))
        
    # retour au menu si on quitte, notifier serveur
    def _quitter_partie(self):
        self.client.quitter_partie()
        self.unbind_all("<Key-r>")
        self.controller.afficher_page("PageMenu")



    # SERVER LISTENING AND RESPONSE HANDLERS

    # fonction d'écoute lors d'une réponse du serveur
    def _process_response(self, response):
        action = response.get("type")
        data = response.get("data", {})

        handler = self.response_handlers.get(action)
        if handler:
            handler(data)
        else:
            print(f"Message inconnu du serveur : {response}")
            

    # le joueur reçoit un tir
    def on_shoot(self, data):
        position = tuple(data["position"])

        # calcule le résultat
        resultat = self.joueur.recevoir_tir(position)
        self.after(0, self._update_adversaire_tir, position, resultat)

        # vérifie si tous ses navires ne sont pas coulés
        if self.controleur_partie.verifier_condition_victoireMulti():
            self.label_instruction.config(
                text="Défaite... Tous vos navires sont coulés."
            )
            self.controller.phase = "finished"
            self.client.fin_partie()

        # notifier adversaire du résultat
        self.client.resultat_tir(position, resultat, self.player_name)

    # initialisation de la partie, puis mise en attente de la phase de placement
    def on_start(self, data):
        opponent_name = data["opponent"]

        self.adversaire.set_name(opponent_name)
        self.controleur_partie.initialiser()
        self.controleur_tour = self.controleur_partie.controleurTour

        self.controller.phase = "waiting"

    # recevoir le résultat de son tir, puis notifier fin de tour au serveur
    def on_result(self, data):
        position = data["position"]
        resultat = data["resultat"]

        self.after(
            0,
            self._dessiner_resultat_tir,
            self.canvas_adversaire,
            *position,
            resultat
        )

        self.controller.phase = "waiting"
        self.client.fin_tour()

    # joueur adverse a perdu, confirmation de victoire et partie finie
    def on_game_over(self, data):
        self.label_instruction.config(
            text="Victoire ! Tous les navires adverses sont coulés."
        )
        self.controleur_partie.terminer_partie()
        self.controller.phase = "finished"

    # joueur adverse déconnecté, confirmation victoire et partie finie
    def on_opponent_left(self, data):
        self.label_instruction.config(
            text="Le joueur adverse s'est déconnecté. Vous gagnez par défaut."
        )
        self.controleur_partie.terminer_partie()
        self.controller.phase = "finished"

    # changement phase de tir
    def on_your_turn(self, data):
        self.controller.phase = "tir"

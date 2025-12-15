class GestionModeJeu:
    def __init__(self, mode_force: str | None = None):
        self.mode_force = mode_force
        self.mode_courant: str | None = None

    def afficher_modes_jeu(self):
        return self.mode_force or "SOLO"

    def lister_modes_disponibles(self):
        return ["SOLO", "MULTI", "SPECTATOR"]

    def initialiser_mode_multijoueur(self):
        self.mode_courant = "MULTI"

    def initialiser_mode_IA_debutant(self):
        self.mode_courant = "SOLO_IA_DEBUTANT"

    def initialiser_mode_IA_avance(self):
        self.mode_courant = "SOLO_IA_AVANCE"

    def initialiser_mode_spectateur(self):
        self.mode_courant = "SPECTATOR"

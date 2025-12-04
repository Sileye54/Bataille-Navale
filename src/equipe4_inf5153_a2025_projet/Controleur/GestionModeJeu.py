class GestionModeJeu:
    def __init__(self, mode_force: str | None = None):
        self.mode_force = mode_force
        self.mode_courant: str | None = None

    def afficherModesJeu(self):
        return self.mode_force or "SOLO"

    def listerModesDisponibles(self):
        return ["SOLO", "MULTI", "SPECTATOR"]

    def initialiserModeMultijoueur(self):
        self.mode_courant = "MULTI"

    def initialiserModeIADebutant(self):
        self.mode_courant = "SOLO_IA_DEBUTANT"

    def initialiserModeIAAvance(self):
        self.mode_courant = "SOLO_IA_AVANCE"

    def initialiserModeSpectateur(self):
        self.mode_courant = "SPECTATOR"

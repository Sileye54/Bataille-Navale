import random
from typing import List, Protocol

from .Joueur import Joueur, Coordonnee


class StrategieTir(Protocol):
    def choisir_tir(self, ia: "AdversaireIA") -> Coordonnee:
        ...

    def enregistrer_tir(self, ia: "AdversaireIA", position: Coordonnee, resultat: str) -> None:
        ...


class StrategieDebutant:
    def __init__(self, rng: random.Random):
        self._rng = rng

    def choisir_tir(self, ia: "AdversaireIA") -> Coordonnee:
        positions_possibles: List[Coordonnee] = []
        for x in range(ia.taille_grille):
            for y in range(ia.taille_grille):
                if (x, y) not in ia.tirs_effectues:
                    positions_possibles.append((x, y))
        if not positions_possibles:
            raise RuntimeError("L'IA ne dispose plus de cases disponibles a viser")
        return self._rng.choice(positions_possibles)

    def enregistrer_tir(self, ia: "AdversaireIA", position: Coordonnee, resultat: str) -> None:
        return


class StrategieAvancee:
    """Chasse-cible : après un touché, explore les cases adjacentes jusqu'à rater ou couler."""

    def __init__(self, rng: random.Random):
        self._rng = rng
        self._cibles_prioritaires: list[Coordonnee] = []

    def choisir_tir(self, ia: "AdversaireIA") -> Coordonnee:
        while self._cibles_prioritaires and self._cibles_prioritaires[0] in ia.tirs_effectues:
            self._cibles_prioritaires.pop(0)

        if self._cibles_prioritaires:
            return self._cibles_prioritaires.pop(0)

        positions_possibles: List[Coordonnee] = []
        for x in range(ia.taille_grille):
            for y in range(ia.taille_grille):
                if (x, y) not in ia.tirs_effectues:
                    positions_possibles.append((x, y))
        if not positions_possibles:
            raise RuntimeError("L'IA ne dispose plus de cases disponibles a viser")
        return self._rng.choice(positions_possibles)

    def enregistrer_tir(self, ia: "AdversaireIA", position: Coordonnee, resultat: str) -> None:
        if resultat == "TOUCHE":
            self._ajouter_cibles_autour(ia, position)
        elif resultat == "COULE":
            self._cibles_prioritaires.clear()

    def _ajouter_cibles_autour(self, ia: "AdversaireIA", position: Coordonnee) -> None:
        x, y = position
        candidats = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
        for cx, cy in candidats:
            if 0 <= cx < ia.taille_grille and 0 <= cy < ia.taille_grille:
                if (cx, cy) not in ia.tirs_effectues and (cx, cy) not in self._cibles_prioritaires:
                    self._cibles_prioritaires.append((cx, cy))


class AdversaireIA(Joueur):
    def __init__(
        self,
        nom: str = "IA",
        taille_grille: int = 10,
        graine: int | None = None,
        strategie: str = "debutant",
    ):
        super().__init__(nom=nom, taille_grille=taille_grille)
        self._rng = random.Random(graine)
        self.strategie = strategie.lower()
        self._strategie_impl: StrategieTir = self._creer_strategie(self.strategie)

    def _creer_strategie(self, nom_strategie: str) -> StrategieTir:
        if nom_strategie == "avance":
            return StrategieAvancee(self._rng)
        return StrategieDebutant(self._rng)

    def choisir_tir(self) -> Coordonnee:
        return self._strategie_impl.choisir_tir(self)

    def enregistrer_tir(self, position: Coordonnee, resultat: str) -> None:
        super().enregistrer_tir(position, resultat)
        self._strategie_impl.enregistrer_tir(self, position, resultat)

# Projet Bataille navale – INF5153 – Automne 2025

## Présentation & lancement du jeu

### Équipe

- Jeffrey Gagné (GAGJ16059711)
- Mery Matossian (MATM10609804)
- Thomas Primeau (PRIT64040202)
- Sileye Lamine Guisse (GUIS08369403)

### Technologies

- Python, Tkinter (GUI), Poetry (build/gestion), SQLite3 (stats), PlantUML (diagrammes), GitLab CI.

### Prérequis

- Python 3.10+
- Poetry installé (`curl -sSL https://install.python-poetry.org | python3 -`)

### Installation & exécution (solo / IA)

```bash
# À la racine du projet
poetry install
poetry run python src/gui/vue_jeu.py
```

Depuis l’interface, choisir “IA” (débutant/avancée), placer vos navires, puis jouer.

### (Tomblob) Instructions multijoueur

---

## Patrons & diagrammes

### Patrons GoF utilisés

- Strategy : IA débutant/avancée via `AdversaireIA` (choix de la stratégie de tir).
- Observer léger : notification des tirs/états via le contrôleur vers la vue.
- Factory simple : choix du mode de jeu dans `GestionModeJeu`/`MoteurJeu` (instanciation de l’adversaire).
- Singleton (logique serveur) : `Serveur` conserve un point d’accès unique pour gérer clients et parties.

### Diagrammes UML

- Architecture logicielle  
  <img src="png/diagrammes/diagramme_architecture.png" alt="Diagramme MVC – Bataille navale" width="70%">
- Cas d'utilisation  
  <img src="png/diagrammes/diagramme_cas_utilisation.png" alt="Diagramme MVC – Bataille navale" width="80%">
- Classes  
  <img src="png/diagrammes/diagramme_classes.png" alt="Diagramme de classe" width="80%">
- Séquences  
  <img src="png/diagrammes/diagramme_sequencee_demarer-et-choixMode.png" alt="Diagramme sequence demarer et choix" width="70%">
  <img src="png/diagrammes/diagramme-sequence-leaderboaard-stats.png" alt="Diagramme sequence leaderboard" width="70%">
  <img src="png/diagrammes/diagramme-sequence-placemeent-navire.png" alt="Diagramme sequence placement" width="70%">
  <img src="png/diagrammes/diagramme-sequence-tiee-resultat.png" alt="Diagramme sequence resultat" width="70%">
- Packages  
  <img src="png/diagrammes/diagramme_packages.png" alt="Diagramme packages" width="70%">
- Composants  
  <img src="png/diagrammes/diagramme_composants.png" alt="Diagramme composants" width="70%">
- Déploiement  
  <img src="png/diagrammes/diagramme_deploiement.png" alt="Diagramme deploiement" width="70%">

### Commandes utiles

- Nettoyer build : `poetry run clean`
- Générer les diagrammes : `poetry run png`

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

### Instructions multijoueur

- Pour l'utilisation locale sur une machine, lancer le serveur dans un terminal

```bash
poetry run serveur
```

- Puis lancer le jeu sur deux terminals différents, un par joueur.
- Depuis l'interface, choisir ```multijoueur```, puis encore sur ``multijoueur`` pour lancer le jumelage à un autre joueur. L'utilisateur devra entrer un nom d'utilisateur qui sera utilisé dans les statistiques et leaderboard. Le jeu affichera une page d'attente jusqu'à confirmation du match-making.
- Un joueur qui se déconnecte en fermant son jeu ou retournant au menu principal rendra la victoire au joueur adverse, qui sera notifié convenablement.
- En supplément, on peut lancer une nouvelle fenêtre de jeu et naviguer dans `multijoueur`, `spectate` puis insérer un ```id``` de partie, pour rejoindre en mode spectateur une partie déjà en cours.
- Le `id` de la partie est assignée par le serveur, commençant par un int `1` et puis `2` pour la prochaine partie lancée, et ainsi de suite... Il recommence à `1` lorsque le serveur est réinitialisé.
- Il existe malheureusement des contraintes face à cette fonctionnalité. Le mode spectateur écoute les réponses serveur des deux joueurs associés à cette dite partie, et donc affichera uniquement les messages courants envoyés entre joueurs. Un spectateur arrivé après la phase de placement ne verra pas les navires sur les deux plateaux, ou potentiellement les tirs précédant le spectating. L'utilisateur voulant rejoindre une partie en tant que spectateur devra donc confirmer sa présence avant toute action des joueurs de la partie.
  
- Il est possible pour plus qu'un spectateur de regarder la même partie.

- Le système multijoueur enregistre automatiquement des logs de chaque partie en ligne, ainsi que chaque appel serveur dans le répertoire `src/logs/`.

- Si nécessaire, il suffit de `Ctrl-C` dans le terminal du serveur pour éteindre de façon sécuritaire son fonctionnement, en cas de bug de partie imprévu.

---

- Pour le moment, le mode multijoueur est réservé à la portée d'une seule machine. Testé maintes fois, l'utilisation de sockets pour la structure client-réseau requiert de jouer avec les permissions du fire-wall et de règles de ports dans l'OS de la machine, afin de pouvoir utiliser une addresse ip publique comme serveur HOST.

- Si désiré, des joueurs peuvent installer `TailScale`, une application de tunneling sécurisé qui crée un réseau de machines virtuel. Il suffit de l'installer et puis de se connecter sur chaque machine de jeu, ainsi que celui du serveur. Bien que ça marche, c'est beaucoup d'efforts et reste comme une fonctionnalité à implémenter dans le futur.


---

- Malheureusement, du à des retards techniques et un manque de conception précis de la structure réseau durant la phase de conception, les statistiques et l'enregistrement fonctionnent uniquement au mode `solo`. Cette fonctionnalité est à implémenter, et causait trop de pollution dans la base de données lors du développement multijoueur.

---

### Instructions tests

- Pour rouler les tests, il suffit de lancer la commande suivante. Sinon, ils sont automatiquement roulés dans le pipeline GitLab.

```bash
poetry run pytest
```

---

## Patrons & diagrammes

### Patrons GoF utilisés

- Strategy : IA débutant/avancée via `AdversaireIA` (choix de la stratégie de tir).
- Observer léger : notification des tirs/états via le contrôleur vers la vue.
- Factory simple : choix du mode de jeu dans `GestionModeJeu`/`MoteurJeu` (instanciation de l’adversaire).
- Singleton (logique serveur) : `Serveur` conserve un point d’accès unique pour gérer clients et parties.
- Observer : `client.set_transfer(self._process_reponse)` permet une écoute passive et continue des messages reçus par le serveur, qui notifient le UI automatiquement.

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

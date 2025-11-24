# Projet Bataille navale – INF5153 – Automne 2025

## 1. Contexte et objectif
Ce projet à comme objectif de développer une application du jeu de Bataille navale permettant de jouer contre un autre joueur en ligne ou contre une IA possédant différents niveaux de difficulté.  

## 2. Équipe
- Jeffrey Gagné (GAGJ16059711)
- Mery Matossian (MATM10609804)
- Thomas Primeau (PRIT64040202)
- Sileye Lamine Guisse (GUIS08369403)

## 3. Technologies 
- Langage : **Python** – Langage simple dont tous les membres ont certaines connaissances et de l'expérience à utiliser. De plus, l'intégration d'un interface graphique avancée se fait plus aisément avec ce language que d'autres.
- Build / gestion de projet : **Poetry**
- Base de données : **SQLite3** – pour la sauvegarde des parties et des statistiques.
- Outil de diagramme : **PlantUML** - pour la conception de diagramme.
- CI : **GitLab-CI** (pipeline tests + build)
- IDE : **VS Code**

## 5. Diagrammes UML
### Diagramme d’architecture logicielle
<p>
  <img src="png/diagrammes/diagramme_architecture.png" alt="Diagramme MVC – Bataille navale" width="70%">
</p>

### Diagramme de cas d'utilisation
<p>
  <img src="png/diagrammes/diagramme_cas_utilisation.png" alt="Diagramme MVC – Bataille navale" width="80%">
</p>

### Diagramme de classes
<p>
  <img src="png/diagrammes/diagramme_classes.png" alt="Diagramme de classe" width="80%">
</p>

### Diagrammes de séquence
<p>
  <img src="png/diagrammes/diagramme_sequencee_demarer-et-choixMode.png" alt="Diagramme sequence demarer et choix" width="70%">
</p>
<p>
  <img src="png/diagrammes/diagramme-sequence-leaderboaard-stats.png" alt="Diagramme sequence leaderboard" width="70%">
</p>
<p>
  <img src="png/diagrammes/diagramme-sequence-placemeent-navire.png" alt="Diagramme sequence placement" width="70%">
</p>
<p>
  <img src="png/diagrammes/diagramme-sequence-tiee-resultat.png" alt="Diagramme sequence resultat" width="70%">
</p>

### Diagramme de packages
<p>
  <img src="png/diagrammes/diagramme_packages.png" alt="Diagramme packages" width="70%">
</p>

### Diagramme de composants
<p>
  <img src="png/diagrammes/diagramme_composants.png" alt="Diagramme composants" width="70%">
</p>

### Diagramme de déploiement
<p>
  <img src="png/diagrammes/diagramme_deploiement.png" alt="Diagramme deploiement" width="70%">
</p>


## 6. Justification de la conception

Cette section explique comment les responsabilités identifiées dans les diagrammes  ont été attribuées en respectant les principes GRASP. L’objectif étant d’obtenir un système modulaire, testable et évolutif.

### 6.1 Controller

La conception met bien en évidence le fait que les événements du système sont reçus par un objet, le controlleur, qui orchestre le reste de la logique.

- Diagramme d'architecture : Démontre clairement que toute interaction passe par le contrôleur.
- Diagrammes de séquence : Les contrôleurs partie et tour reçoivent toujours le premier message de l'acteur pour orchestrer la logique d'exécution.
- Diagramme de composant : le composant `Application Client` contient le `GameControlleur`, représentant la même responsabilité mais vue d'un côté de déploiement. 

### 6.2 Information expert

Notre conception suit bien ce patron du fait que la logique métier est bien rangée avec les données qui la concernent pour l'exécution. 

- Diagramme de classes : `GestionnaireGrille` s'occupe de la vérification et l'enregistrements des navires, parce qu'il possède la grille. Les objets `Navire` et `Grille` déterminent eux-mêmes leurs états respectifs. 
- Diagrammes de séquence : Le contrôleur envoie vers les classes expertes moteur/grille la responsabilité de vérification des tirs et des placements. Il ne recalcule rien par lui-même.

Plusieurs autres exemples peuvent démontrer que chaque classe et objet sont répartis de façon à ne pas dépendre des autres.

### 6.3 Faible couplage / Haute Cohésion

Le système est structuré pour que chaque module remplisse une seule responsabilité tout en limitant ses dépendances externes.

- Diagramme de packages : Les classes `Joueur`, `Controleur`, `MoteurJeu`, `Reseau`, `Services`, `BD` sont tous séparés, représentant un faible couplage.
- Diagramme d’architecture : La vue ne parle qu’au contrôleur créant qu'une seule dépendance nécessaire et lit le modèle, créant un faible couplage de la vue.
- Diagramme de composants : le client parle à `GestionReseauClient`, pas directement au serveur, donc le reste du client n’est pas couplé au protocole.
- Diagramme de classes : `ControleurPartie` délègue à `ControleurTour`, `GestionnaireStats`, `ServiceLeaderboard` au lieu de tout faire lui-même, indiquant alors une forte cohésion du contrôleur et un couplage limité.

### 6.4 Polymorphisme et Protection des variations

Le jeu est conçu pour accepter plusieurs comportements différents sans modifier la logique existante.

- Diagramme de cas d’utilisation : Plusieurs cas différents comme : `Jouer vs IA débutant`, `Jouer vs IA avancé`, `Jouer vs Humain en ligne` démontre plusieurs variations pour un cas de base étant simplement. 
- Diagramme de classes : La conception possède une hiérarchie `Joueur` : `JoueurHumain`, `AdversaireHumain`, `AdversaireIA`. Le contrôleur peut donc manipuler un joueur sans savoir lequel, faisant utilisation du polymorphisme.
Architecture : la ligne Ctrl --> IA : stratégie de tir (si mode IA) montre que le contrôleur appelle juste la stratégie, pas une classe concrète, protégeant ainsi la variation de l’IA.
Diagramme de séquence : Il y a un alt pour `mode IA débutant`, `IA avancé` et `multijoueur` illustrant bien le polymorphisme selon le contexte de la partie.

### 6.5 Indirection

L’indirection est utilisée pour découpler la logique de jeu des détails techniques (réseau, persistance).

- Diagramme architecture : Il y a un synchronisation en ligne si multijoueur passant du contrôleur au `ServeurMultijoueur`, donc le contrôleur ne connaît pas le serveur concrêt, mais il passe par un composant réseau.
- Diagramme de classes : Il y a une interface `Reseau` utilisé par `ServiceAuthentification` créant une indirection pour découpler la logique du protocole.
- Diagramme de séquence (tir) : `ControleurTour` vers Reseau illustre un découplage, car le contrôleur délègue la persistance réseau plutôt que de la gérer directement.

### 6.6 Résumé

En résumé, chaque diagramme soutient les principes GRASP : les contrôleurs orchestrent, les experts gèrent leurs données, les modules restent faiblement couplés et la conception anticipe l’évolution du système (nouvelles IA, nouveaux modes de jeu, changements de protocole, etc.). Notre conception a donc clairement tourné vers le respect des patrons GRASP.

## 7. Instructions de build / exécution

S'assurer d'installer ```Poetry``` sur sa machine :
```
curl -sSL https://install.python-poetry.org | python3 -
```

Installer les dépendances du projet (crée un environnement virtuel en même temps) :
```
poetry install
```

Détruire le build et enlever l'environnement virtuel :
```
poetry env remove python
```

Nettoyer les fichiers de build générés (similaire à ```make clean```) :
```
poetry run clean
```

Les PNGs des diagrammes sont déjà générés pour les voir sur le README du gitlab dans un folder ```png/diagrammes``` en dehors de ```src/```.

D'autres images ou screenshots peuvent être insérés dans ce répertoire lors du codage et testage.

Ils ne font pas partie du build pour éviter des calculs supplémentaires lors du développement, mais on peut générer les diagrammes utilisant la commande ci-dessous.
```
poetry run png
```




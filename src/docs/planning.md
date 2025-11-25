### Mery.M : Model + BD + Tests

* **Classes UML :** `Grille`, `Case`, `Navire` (et sous-classes), `GestionnaireGrille`, `GestionnaireStats`, `BD`, `ServiceLeaderboard`.
* **Responsabilités Clés :**
  * Implémentation de la structure de données (Grille 10x10).
  * Validation des règles de placement (pas de chevauchement).
  * Gestion de la base de données (SQLite/JSON) pour les stats et sauvegardes.
  * **QA Lead :** Écriture des Tests Unitaires pour valider le moteur du Siileye.

### Siileye : Logique & IA

* **Classes UML :** `MoteurJeu`, `ControleurPartie`, `ControleurTour`, `AdversaireIA`, `Niveau`.
* **Responsabilités Clés :**
  * Boucle principale du jeu (Gestion des tours, conditions de victoire).
  * Traitement des tirs (Touché/Coulé/À l'eau).
  * Algorithmes de l'IA (Mode Aléatoire pour débutant + Mode "Chasse & Cible" pour avancé).

### TomBlob : Réseau

* **Classes UML :** `Reseau`, `ServiceAuthentification`, `Joueur` (Abstrait), `AdversaireHumain`,`GestionModeJeu`, `JoueurHumain`.
* **Responsabilités Clés :**
  * Architecture Client/Serveur ou P2P (Sockets Python).
  * Sérialisation des coups (Envoi JSON : `{x:1, y:2, result: "TOUCH"}`).
  * Gestion des délais, déconnexions et synchronisation de l'état.

### Jefferino : GUI

* **Classes UML :**  Vues (Fenêtres, Boutons, Canvas).
* **Responsabilités Clés :**
  * Développement des fenêtres (Menu, Plateau, Fin de partie).
  * Gestion des événements souris (Clic sur la grille).
  * Intégration visuelle des états.
  * Liaison entre l'interface et le contrôleur (Callbacks).

---

## 2. Planning sur 4 Semaines (Sprints)

### SEMAINE 1

**Objectif :** Avoir des classes vides qui communiquent et une fenêtre qui s'ouvre.

| Rôle | Tâches |
| :--- | :--- |
| **Mery.** | Créer les classes `Grille`, `Navire`. Coder `verifierPlacementValide`. Créer le schéma BDD. |
| **Siileye** | Coder le squelette de la boucle de jeu (`MoteurJeu`). Définir les états de partie. |
| **TomBlob** | Mettre en place un serveur "Echo" simple (socket) pour tester la communication entre 2 scripts. |
| **Jefferino** | Maquetter les fenêtres (vide). Afficher une grille statique (lignes et colonnes). |
| **JALON** | *Le code compile sans erreur. On peut lancer une fenêtre vide.* |

### SEMAINE 2

**Objectif :** Pouvoir jouer une partie complète seul contre une IA "bête" (random).

| Rôle | Tâches |
| :--- | :--- |
| **Mery.** | Finaliser la logique de placement. Écrire les tests unitaires pour `MoteurJeu`. |
| **Siileye** | Implémenter le tir (`effectuerTir`), la gestion des tours et la détection "Coulé". IA Débutant (Random). |
| **TomBlob** | Définir le protocole d'échange (JSON). Réussir à envoyer un tir d'une machine à l'autre (console). |
| **Jefferino** | Rendre la grille interactive : cliquer sur une case renvoie (x,y) dans la console. Afficher les navires placés. |
| **JALON** | *Jeu solo fonctionnel (mode console ou GUI basique).* |

### SEMAINE 3

**Objectif :** Le mode Multijoueur fonctionne et l'IA devient intelligente.

| Rôle | Tâches |
| :--- | :--- |
| **Mery.** | Implémenter la sauvegarde de fin de partie en BDD (`GestionnaireStats`). Tests de non-régression. |
| **Siileye** | Coder l'IA Avancée (Probabilités ou recherche autour des touches). |
| **TomBlob** | Intégrer le réseau dans le `MoteurJeu`. Gérer l'attente du tour adverse (blocage/thread). |
| **Jefferino** | Connecter le GUI au Moteur réel. Afficher les résultats des tirs graphiquement (couleurs/images). |
| **JALON** | *Mode Multijoueur fonctionnel. Les stats s'enregistrent.* |

### SEMAINE 4

**Objectif :** Assemblage final, correction de bugs et UX.

| Rôle | Tâches |
| :--- | :--- |
| **Mery.** | Optimisation du code. Vérification des cas limites (bords de carte). Aide au Jefferino. |
| **Siileye** | Équilibrage de la difficulté IA. Nettoyage du code mort. |
| **TomBlob** | Gérer les déconnexions brutales (Message "Adversaire parti"). Aide au Jefferino. |
| **Jefferino** | Menus de navigation, Écran de victoire/défaite, Affichage du Leaderboard (via Mery.). |
| **FIN** | *Livraison du projet (Release v1.0).* |

---

## 3. Contrats d'Interface (À valider au Jour 1)

Pour éviter les conflits, l'équipe s'engage sur :

1. **Coordonnées :** La case en haut à gauche est `(0,0)` ou `(1,1)` ? Axe X horizontal ou vertical ?
    * *Suggestion :* `(0,0)` en haut à gauche, `x` = colonne (horizontal), `y` = ligne (vertical).
2. **Protocole Réseau :**
    * Format : JSON.

```
    // Rejoindre une partie
{
    "type": "JOIN_GAME",
    "player": "Alice"
}

// Placer un navire
{
    "type": "PLACE_SHIP",
    "ship": "PorteAvion",
    "positions": [[0,0], [0,1], [0,2], [0,3], [0,4]]
}

// Effectuer un tir
{
    "type": "SHOOT",
    "position": [5, 7],
    "result": "TOUCHE"
}

// Fin de partie
{
    "type": "GAME_OVER",
    "winner": "Alice"
}

// Rejoindre comme spectateur
{
    "type": "JOIN_AS_SPECTATOR",
    "game_id": "12345"
}
```

3. **Librairies imposées :**
    * GUI : `Tkinter`
    * BD : `SQLite3` (natif Python).
    * Test : `unittest` (natif Python).

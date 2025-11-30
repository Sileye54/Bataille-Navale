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

### SEMAINE 1 (Référence, clôturée)

**État :** Squelette du jeu en place, communication réseau basique et première maquette GUI livrés.  

### SEMAINE 2

**Objectif :** Partie solo jouable contre IA débutante + base de données opérationnelle.

| Rôle | Tâches détaillées |
| :--- | :--- |
| **Mery.** | Clôturer `Grille`/`Navire` et `verifierPlacementValide`. Valider le schéma SQLite (tables parties, coups, leaderboard) + script de création. Écrire les tests unitaires sur validation de placement et persistance minimale. |
| **Siileye** | Compléter `MoteurJeu`: gestion des tours, états de partie, fonction `effectuerTir` (Touché/Coulé/À l'eau). Implémenter IA débutante (tir aléatoire non répété). Ajouter tests unitaires pour la boucle de jeu. |
| **TomBlob** | Finaliser protocole JSON (diagramme de messages). Envoyer/réception d'un tir entre deux clients (socket TCP) avec sérialisation/désérialisation et logs. Gérer un timeout simple côté client. |
| **Jefferino** | Grille interactive : clic -> coordonnées, placement visuel des navires, feedback de tir (couleurs). Lier les callbacks GUI aux méthodes du contrôleur. |
| **JALON** | Démo locale : une partie complète en solo (console ou GUI) avec persistance de base en SQLite et tests unitaires verts (placement + boucle de jeu). |

### SEMAINE 3

**Objectif :** Multijoueur stable, IA avancée et UX finalisée.

| Rôle | Tâches détaillées |
| :--- | :--- |
| **Mery.** | `GestionnaireStats` complet : sauvegarde de fin de partie, lecture du leaderboard, tests de non-régression BD. Optimiser les vérifications de bords/cas limites. |
| **Siileye** | IA avancée (chasse-cible ou probabilités). Gestion des états réseau dans `MoteurJeu` (verrouillage du tour, synchro des grilles). Nettoyage du code mort. |
| **TomBlob** | Intégration réseau complète dans `MoteurJeu` (client/serveur ou P2P choisi). Gestion des déconnexions/brutales et message "Adversaire parti". Tests end-to-end réseau (script de validation). |
| **Jefferino** | Connexion GUI ↔ moteur/réseau : affichage dynamique des tirs/résultats, menus de navigation, écrans victoire/défaite, affichage du leaderboard (appel BD). Ajustements UX (états désactivés, messages d'erreur réseau). |
| **FIN/JALON** | Build de release jouable : mode multi fonctionnel, stats enregistrées, IA avancée active, parcours utilisateur complet depuis menu jusqu'à fin de partie. |

---

## 3. Contrats d'Interface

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
    * BD : `SQLite3`
    * Test : `unittest`

import socket
import json
import threading
import random
import logging
from datetime import datetime
import os

class Serveur:
    def __init__(self):
        self.HOST = "0.0.0.0"
        self.PORT = 5555
        self.clients = {}
        self.serveur = None
        self.current_game_id = 1
        
        self.server_log = logging.getLogger("serveur")
        self.server_log.setLevel(logging.INFO)
        
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        server_logfile = f"src/logs/server_{timestamp}.log"
        
        server_handler = logging.FileHandler(server_logfile)
        server_handler.setFormatter(logging.Formatter('%(asctime)s - [%(levelname)s] - %(message)s'))
        self.server_log.addHandler(server_handler)

    def lancer_threading(self):
        t = threading.Thread(target=self.lancer_serveur, daemon=True)
        t.start()

    def lancer_serveur(self):
        self.serveur = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.serveur.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            self.serveur.bind((self.HOST, self.PORT))
            self.serveur.listen()
            self.server_log.info("Serveur démarré et en écoute sur %s:%d", self.HOST, self.PORT)

            while True:
                client_socket, client_ip = self.serveur.accept()
                self.server_log.info("Client connecté: %s", client_ip)
                self.clients[client_socket] = {"address": client_ip, "spectator": 0, "name": None, "opponent": None}

                threading.Thread(target=self.ecouteRequete, args=(client_socket,), daemon=True).start()
        except Exception as e:
            self.server_log.info("Erreur serveur : %s", e)
        finally:
            self.server_log.info("Fermeture du serveur...")
            self.serveur.close()
        
    def create_game_log(self, player1, player2):
        game_id = self.clients[player1]['game_id']
        
        logfile = f"src/logs/games/game_{game_id}.log"
        logger = logging.getLogger(f"game_{game_id}")
        logger.setLevel(logging.INFO)
        
        logger.handlers.clear()
        
        if not logger.handlers:
            handler = logging.FileHandler(logfile, mode="w")
            handler.setFormatter(logging.Formatter('%(asctime)s [GAME] - %(message)s'))
            logger.addHandler(handler)
            
        logger.propagate = False
        
        logger.info(f"Début de la partie {game_id} entre {self.clients[player1]['name']} et {self.clients[player2]['name']}")
        return logger        
        
    def deconnexion(self, client_socket):
        opponent = self.clients[client_socket].get("opponent")

        if opponent is not None:
            try:
                self.envoyerReponse(opponent, {"type": "OPPONENT_LEFT", "data": {"name": self.clients[client_socket]['name']}})
                
            except:
                pass

            self.clients[opponent]["opponent"] = None

        try:
            client_socket.close()
        except:
            pass
        
        name = self.clients[client_socket]['name']
        del self.clients[client_socket]
        
        self.server_log.info("Client déconnecté : %s", name)
        
    
    def envoyerReponse(self, client_socket, data):
        message = json.dumps(data) + "\n"
        self.server_log.info("Envoi au client %s : %s", self.clients[client_socket]['address'], message.strip())
        client_socket.send(message.encode())

    def ecouteRequete(self, client_socket):
        client_file = client_socket.makefile("r")
        
        while True:
            ligne = client_file.readline()
            if not ligne:
                break

            try:
                requete = json.loads(ligne)
            except json.JSONDecodeError:
                self.server_log.info("Client %s envoyé un format JSON invalide dans la requete : %s.", self.clients[client_socket]['address'], ligne)
                continue

            self.traiterRequete(client_socket, requete)

    def traiterRequete(self, client_socket, requete):
        type = requete.get("type")
        data = requete.get("data", {})
        
        game_logger = self.clients[client_socket].get("log")
        
        if self.clients[client_socket]["opponent"] is not None:
            opponent_socket = self.clients[client_socket]["opponent"]
        
        if type == "JOIN_GAME":
            self.clients[client_socket]["name"] = data['name']
            self.clients[client_socket]["turn"] = False
            self.clients[client_socket]["ready"] = False
            
            self.jumelageJoueurs(client_socket)
            return
        
        elif type == "SHOOT":
            if game_logger:
                game_logger.info(f"{self.clients[client_socket]['name']} a tiré sur {data['position']}")
            
            self.envoyerReponse(opponent_socket, requete)
            return
        
        elif type == "RESULT":
            if game_logger:
                game_logger.info(f"{data['resultat']}")
                
            self.envoyerReponse(opponent_socket, requete)
            return
        
        elif type == "GAME_OVER":
            if game_logger:
                game_logger.info(f"{self.clients[client_socket]['name']} a perdu la partie.")
                
            self.envoyerReponse(opponent_socket, requete)
            return
        
        elif type == "END_TURN":
            self.clients[client_socket]["turn"] = False

            if game_logger:
                game_logger.info(f"{self.clients[client_socket]['name']} a terminé son tour.")

            if opponent_socket:
                self.clients[opponent_socket]["turn"] = True
                self.envoyerReponse(opponent_socket, {"type": "YOUR_TURN", "data": {}})
            return
        
        elif type == "READY":
            if game_logger:
                game_logger.info(f"{self.clients[client_socket]['name']} est prêt.")
            
            self.clients[client_socket]["ready"] = True
            opponent = self.clients[client_socket]["opponent"]
            if opponent_socket is None:
                if game_logger:
                    game_logger.info("Adversaire non existant, ignorant ce message")
                return

            if opponent and self.clients[opponent]["ready"]:
                starter = random.choice([client_socket, opponent])
                other = self.clients[starter]["opponent"]

                self.clients[starter]["turn"] = True
                self.clients[other]["turn"] = False

                self.envoyerReponse(starter, {"type": "START", "data": {"opponent": self.clients[opponent]["name"] }})
                self.envoyerReponse(other,   {"type": "START", "data": {"opponent": self.clients[client_socket]["name"]}})
                self.envoyerReponse(starter, {"type": "YOUR_TURN", "data": {}})
            return

        elif type == "QUIT":
            self.deconnexion(client_socket)
            return
        
        else:
            raise RuntimeError("Type de requête inconnue : %s", type)
            
    def jumelageJoueurs(self, client_socket):
        self.server_log.info("Tentative de jumelage pour le joueur: %s", self.clients[client_socket]['name'])
        
        for socket_adverse, data in self.clients.items():
            if socket_adverse is client_socket:
                continue
            if data["opponent"] is None:
                self.clients[client_socket]["opponent"] = socket_adverse
                self.clients[socket_adverse]["opponent"] = client_socket
                
                self.clients[client_socket]["game_id"] = self.current_game_id
                self.clients[socket_adverse]["game_id"] = self.current_game_id
                
                self.current_game_id += 1
                
                game_logger = self.create_game_log(client_socket, socket_adverse)
                self.clients[client_socket]["log"] = game_logger
                self.clients[socket_adverse]["log"] = game_logger
                
                game_logger.info(f"Joueurs jumelés: {self.clients[client_socket]['name']} vs {self.clients[socket_adverse]['name']}")
                logging.info(f"Partie commencée, les joueurs peuvent placer leurs bateaux.")                
                
                self.envoyerReponse(client_socket, {"type": "PLACE_BOATS", "data": {}})
                self.envoyerReponse(socket_adverse, {"type": "PLACE_BOATS", "data": {}})
                return 1
            
        self.server_log.info("En recherche d'un adversaire pour le joueur: %s", self.clients[client_socket]['name'])
        return 0
import socket
import json
import threading
import random
import logging
from datetime import datetime

class Serveur:
    def __init__(self):
        self.HOST = "0.0.0.0"
        self.PORT = 5555
        self.clients = {}
        self.spectators = {}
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
                self.clients[client_socket] = {"address": client_ip, "spectators": [], "name": None, "opponent": None, "ready": False, "game_id": 0}

                threading.Thread(target=self.ecoute_requete, args=(client_socket,), daemon=True).start()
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
                self.envoyer_reponse(opponent, {"type": "OPPONENT_LEFT", "data": {"name": self.clients[client_socket]['name']}})
                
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
        
    
    def envoyer_reponse(self, client_socket, data):
        message = json.dumps(data) + "\n"
        self.server_log.info("Envoi au client %s : %s", self.clients[client_socket]['address'], message.strip())
        client_socket.send(message.encode())
        
        for spectator_socket, data in list(self.spectators.items()):
            if (data["game_id"] == self.clients[client_socket]["game_id"] and client_socket != spectator_socket):
                try:
                    spectator_socket.send(message.encode())
                except OSError:
                    print("oserror")

    def ecoute_requete(self, client_socket):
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

            self.traiter_requete(client_socket, requete)

    def traiter_requete(self, client_socket, requete):
        type = requete.get("type")
        data = requete.get("data", {})
        
        game_logger = self.clients[client_socket].get("log")
        
        if self.clients[client_socket]["opponent"] is not None:
            opponent_socket = self.clients[client_socket]["opponent"]
        
        if type == "JOIN_GAME":
            self.clients[client_socket]["name"] = data['name']
            self.clients[client_socket]["turn"] = False
            self.clients[client_socket]["ready"] = False
            
            self.jumelage_joueurs(client_socket)
            return
        
        elif type == "SHOOT":
            if game_logger:
                game_logger.info(f"{self.clients[client_socket]['name']} a tiré sur {data['position']}")
            
            self.envoyer_reponse(opponent_socket, requete)
            return
        
        elif type == "RESULT":
            if game_logger:
                game_logger.info(f"{data['resultat']}")
            
            self.envoyer_reponse(opponent_socket, requete)
            return
        
        elif type == "GAME_OVER":
            if game_logger:
                game_logger.info(f"{self.clients[client_socket]['name']} a perdu la partie.")
                
            self.envoyer_reponse(opponent_socket, requete)
            return
        
        elif type == "END_TURN":
            self.clients[client_socket]["turn"] = False

            if game_logger:
                game_logger.info(f"{self.clients[client_socket]['name']} a terminé son tour.")

            if opponent_socket:
                self.clients[opponent_socket]["turn"] = True
                self.envoyer_reponse(opponent_socket, {"type": "YOUR_TURN", "data": {}})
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

                self.envoyer_reponse(starter, {"type": "START", "data": {"opponent": self.clients[opponent]["name"] }})
                self.envoyer_reponse(other,   {"type": "START", "data": {"opponent": self.clients[client_socket]["name"]}})
                self.envoyer_reponse(starter, {"type": "YOUR_TURN", "data": {}})
            return

        elif type == "QUIT":
            self.deconnexion(client_socket)
            return
        
        elif type == "QUIT_SPECTATE":
            self.clean_spectators(client_socket)
            self.deconnexion(client_socket)
            return
        
        elif type == "SPECTATE":
            self.spectate(client_socket, data.get("game_id"))
            
        elif type == "PLACE_SHIP":
            self.envoyer_reponse(client_socket, requete)
            
        elif type == "GET_NAMES":
            game_id = self.spectators[client_socket]["game_id"]
            player1 = player2 = None
            for socket, data in self.clients.items():
                if data.get("game_id") == game_id:
                    player1 = data["name"]
                    opponent_sock = data.get("opponent")
                    player2 = self.clients[opponent_sock]["name"] if opponent_sock else None
                    break
            requete["data"]["player1"] = player1
            requete["data"]["player2"] = player2
            self.envoyer_reponse(client_socket, requete)
        
        else:
            raise RuntimeError("Type de requête inconnue : %s", type)
            
    def jumelage_joueurs(self, client_socket):
        self.server_log.info("Tentative de jumelage pour le joueur: %s", self.clients[client_socket]['name'])
        
        for socket_adverse, data in self.clients.items():
            if socket_adverse is client_socket:
                continue
            if data["opponent"] is None:
                client_obj = self.clients[client_socket]
                adverse_obj = self.clients[socket_adverse]
                
                client_obj["opponent"] = socket_adverse
                adverse_obj["opponent"] = client_socket
                
                client_obj["game_id"] = self.current_game_id
                adverse_obj["game_id"] = self.current_game_id
                
                self.current_game_id += 1
                
                game_logger = self.create_game_log(client_socket, socket_adverse)
                client_obj["log"] = game_logger
                adverse_obj["log"] = game_logger
                
                game_logger.info(f"Joueurs jumelés: {client_obj['name']} vs {adverse_obj['name']}")
                logging.info(f"Partie commencée, les joueurs peuvent placer leurs bateaux.")                
                
                self.envoyer_reponse(client_socket, {"type": "PLACE_SHIPS", "data": {"name": client_obj["name"]}})
                self.envoyer_reponse(socket_adverse, {"type": "PLACE_SHIPS", "data": {"name": adverse_obj["name"]}})
                return 1
            
        self.server_log.info("En recherche d'un adversaire pour le joueur: %s", self.clients[client_socket]['name'])
        return 0
    
    def clean_spectators(self, client_socket):
        if client_socket in self.spectators:
            del self.spectators[client_socket]
    
    def spectate(self, client_socket, game_id):
        self.server_log.info("Tentative de rejoignage en mode spectateur de la partie %s", game_id)
        for socket, data in self.clients.items():
            if data.get("game_id") == game_id:
                if client_socket not in self.spectators:
                    self.spectators[client_socket] = {"game_id": game_id}
                    self.envoyer_reponse(client_socket, {"type": "SPECTATING_OK", "data": {}})
                    return 1
                else:
                    print("already spectating ??")
        self.server_log.info("Partie %s injoignable ou non-existante.", game_id)
        return 0
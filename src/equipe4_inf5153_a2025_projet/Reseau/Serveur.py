import socket
import json
import threading
import random
import logging
from datetime import datetime

class Serveur:
    def __init__(self):
        # éventuellement remplacer par addresse ip locale de la machine qui roule le serveur
        self.HOST = "0.0.0.0"
        self.PORT = 5555
        self.clients = {}
        self.spectators = {}
        self.serveur = None
        self.current_game_id = 1
        
        # logging au niveau du serveur
        self.server_log = logging.getLogger("serveur")
        self.server_log.setLevel(logging.INFO)
        
        # création du log serveur à la date courante
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        server_logfile = f"src/logs/server_{timestamp}.log"
        
        # init du log handler
        server_handler = logging.FileHandler(server_logfile)
        server_handler.setFormatter(logging.Formatter('%(asctime)s - [%(levelname)s] - %(message)s'))
        self.server_log.addHandler(server_handler)
        
        self.handlers = {
            "JOIN_GAME": self.handle_join_game,
            "SHOOT": self.handle_shoot,
            "RESULT": self.handle_result,
            "GAME_OVER": self.handle_game_over,
            "END_TURN": self.handle_end_turn,
            "READY": self.handle_ready,
            "QUIT": self.handle_quit,
            "QUIT_SPECTATE": self.handle_quit_spectate,
            "SPECTATE": self.handle_spectate,
            "PLACE_SHIP": self.handle_place_ship,
            "GET_NAMES": self.handle_get_names,
        }

    # part un thread spécifiquement pour le serveur
    def lancer_threading(self):
        t = threading.Thread(target=self.lancer_serveur, daemon=True)
        t.start()

    # relie le serveur à un socket, part une écoute dans un thread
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
        
    # crée un log par game, avec sa propre info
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
        
    # déconnecte un client du serveur
    def deconnexion(self, client_socket):
        opponent = self.clients[client_socket].get("opponent")

        if opponent is not None:
            try:
                # notifier adversaire de la deconnection
                self.envoyer_reponse(opponent, {"type": "OPPONENT_LEFT", "data": {"name": self.clients[client_socket]['name']}})
                
            except:
                pass

            # cleanup de l'adversaire
            self.clients[opponent]["opponent"] = None

        try:
            client_socket.close()
        except:
            pass
        
        name = self.clients[client_socket]['name']
        del self.clients[client_socket]
        
        self.server_log.info("Client déconnecté : %s", name)
        
    # envoi de reponse json à un socket cible
    def envoyer_reponse(self, client_socket, data):
        message = json.dumps(data) + "\n"
        self.server_log.info("Envoi au client %s : %s", self.clients[client_socket]['address'], message.strip())
        client_socket.send(message.encode())
        
        # forwarding du message à tous les spectateurs qui sont reliés à la game courante
        for spectator_socket, data in list(self.spectators.items()):
            if (data["game_id"] == self.clients[client_socket]["game_id"] and client_socket != spectator_socket):
                try:
                    spectator_socket.send(message.encode())
                except OSError:
                    print("oserror")

    # lecture d'une requete cliente json, puis traitement
    def ecoute_requete(self, client_socket):
        client_file = client_socket.makefile("r")
        try:
            while True:
                ligne = client_file.readline()
                if not ligne:
                    break
                
                try:
                    requete = json.loads(ligne)
                except json.JSONDecodeError:
                    self.server_log.info(
                        "Client %s envoyé un format JSON invalide : %s",
                        self.clients[client_socket]['address'],
                        ligne
                    )
                    continue
                
                self.traiter_requete(client_socket, requete)
    
        except (ConnectionResetError, OSError):
            pass
        finally:
            client_socket.close()

    # traitement d'une requete json, selon son handler de type
    def traiter_requete(self, client_socket, requete):
        type = requete.get("type")
        data = requete.get("data", {})

        handler = self.handlers.get(type)
        if not handler:
            raise RuntimeError(f"Type de requête inconnue : {type}")

        handler(client_socket, data)
            
    # cherche de la place dans self.clients pour jumeler deux joueurs
    def jumelage_joueurs(self, client_socket):
        self.server_log.info("Tentative de jumelage pour le joueur: %s", self.clients[client_socket]['name'])
        
        # si un tel client est connecté et n'a pas encore d'adversaire, on match
        for socket_adverse, data in self.clients.items():
            if socket_adverse is client_socket:
                continue
            if data["opponent"] is None and data["name"] is not None:
                client_obj = self.clients[client_socket]
                adverse_obj = self.clients[socket_adverse]
                
                client_obj["opponent"] = socket_adverse
                adverse_obj["opponent"] = client_socket
                
                # associer un id de game aux deux joueurs
                client_obj["game_id"] = self.current_game_id
                adverse_obj["game_id"] = self.current_game_id
                
                # incrémentation du id de game pour games subséquentes si le serveur reste en vie
                self.current_game_id += 1
                
                game_logger = self.create_game_log(client_socket, socket_adverse)
                client_obj["log"] = game_logger
                adverse_obj["log"] = game_logger
                
                game_logger.info(f"Joueurs jumelés: {client_obj['name']} vs {adverse_obj['name']}")
                logging.info(f"Partie commencée, les joueurs peuvent placer leurs bateaux.")                
                
                # fin de jumelage équivaut au début de phase de placement
                self.envoyer_reponse(client_socket, {"type": "PLACE_SHIPS", "data": {"name": client_obj["name"]}})
                self.envoyer_reponse(socket_adverse, {"type": "PLACE_SHIPS", "data": {"name": adverse_obj["name"]}})
                return 1
            
        self.server_log.info("En recherche d'un adversaire pour le joueur: %s", self.clients[client_socket]['name'])
        return 0
    
    # cleanup d'un spectateur dans la liste
    def clean_spectators(self, client_socket):
        if client_socket in self.spectators:
            del self.spectators[client_socket]
    
    # reliement d'un socket spectateur à une game, si elle existe, puis envoi de confirmation au spectateur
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
    
    
    
    
    # REQUEST HANDLERS
    
    # init d'un client et début jumelage (si possible)
    def handle_join_game(self, client_socket, data):
        client = self.clients[client_socket]
        client["name"] = data["name"]
        client["turn"] = False
        client["ready"] = False

        self.jumelage_joueurs(client_socket)

    # forward d'un tir à son adversaire
    def handle_shoot(self, client_socket, data):
        client = self.clients[client_socket]
        opponent = client["opponent"]

        if client.get("log"):
            client["log"].info(f"{client['name']} a tiré sur {data['position']}")

        self.envoyer_reponse(opponent, {
            "type": "SHOOT",
            "data": data
        })
        
    # forward d'un résultat de tir à son adversaire
    def handle_result(self, client_socket, data):
        client = self.clients[client_socket]
        opponent = client["opponent"]

        if client.get("log"):
            client["log"].info(data["resultat"])

        self.envoyer_reponse(opponent, {
            "type": "RESULT",
            "data": data
        })
    
    # forward d'une fin de partie du joueur perdant au gagnant
    def handle_game_over(self, client_socket, data):
        client = self.clients[client_socket]
        opponent = client["opponent"]

        if client.get("log"):
            client["log"].info(f"{client['name']} a perdu la partie.")

        self.envoyer_reponse(opponent, {
            "type": "GAME_OVER",
            "data": data
        })

    # confirmation de tour
    def handle_end_turn(self, client_socket, data):
        client = self.clients[client_socket]
        opponent = client["opponent"]

        client["turn"] = False

        if client.get("log"):
            client["log"].info(f"{client['name']} a terminé son tour.")

        if opponent:
            self.clients[opponent]["turn"] = True
            self.envoyer_reponse(opponent, {"type": "YOUR_TURN", "data": {}})

    # confirme un client comme étant prêt
    def handle_ready(self, client_socket, data):
        client = self.clients[client_socket]
        opponent = client["opponent"]

        client["ready"] = True

        if client.get("log"):
            client["log"].info(f"{client['name']} est prêt.")

        if not opponent:
            return

        # si joueur adverse est prêt aussi, et match non commencé
        if (
            self.clients[opponent]["ready"]
            and not client.get("started")
        ):
            client["started"] = True
            self.clients[opponent]["started"] = True

            # établir le joueur qui commence aléatoirement
            starter = random.choice([client_socket, opponent])
            other = self.clients[starter]["opponent"]

            self.clients[starter]["turn"] = True
            self.clients[other]["turn"] = False

            # on envoi une confirmation du début de la phase de tir, et le OK pour celui qui commence
            self.envoyer_reponse(starter, {
                "type": "START",
                "data": {"opponent": self.clients[other]["name"]}
            })
            self.envoyer_reponse(other, {
                "type": "START",
                "data": {"opponent": self.clients[starter]["name"]}
            })
            self.envoyer_reponse(starter, {
                "type": "YOUR_TURN",
                "data": {}
            })

    # déconnecte un socket
    def handle_quit(self, client_socket, data):
        self.deconnexion(client_socket)

    # déconnecte un spectateur et l'enlève de la liste
    def handle_quit_spectate(self, client_socket, data):
        self.clean_spectators(client_socket)
        self.deconnexion(client_socket)

    # commence la mise en spectateur à une game
    def handle_spectate(self, client_socket, data):
        game_id = data.get("game_id")
        self.spectate(client_socket, game_id)

    # forward l'envoi d'un bateau au même socket source
    def handle_place_ship(self, client_socket, data):
        self.envoyer_reponse(client_socket, {
            "type": "PLACE_SHIP",
            "data": data
        })

    # envoi du nom des 2 joueurs d'une partie que l'on tente regarder
    def handle_get_names(self, client_socket, data):
        game_id = self.spectators[client_socket]["game_id"]

        player1 = player2 = None
        for socket_, cdata in self.clients.items():
            if cdata.get("game_id") == game_id:
                player1 = cdata["name"]
                opp = cdata.get("opponent")
                player2 = self.clients[opp]["name"] if opp else None
                break

        self.envoyer_reponse(client_socket, {
            "type": "GET_NAMES",
            "data": {
                "player1": player1,
                "player2": player2
            }
        })

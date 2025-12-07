import socket
import json
import threading
import random

class Serveur:
    def __init__(self):
        self.HOST = "127.0.0.1"
        self.PORT = 5555
        self.clients = {}
        self.serveur = None


    def lancer_threading(self):
        t = threading.Thread(target=self.lancer_serveur, daemon=True)
        t.start()

    def lancer_serveur(self):
        self.serveur = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.serveur.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            self.serveur.bind((self.HOST, self.PORT))
            self.serveur.listen()
            print(f"Serveur en écoute sur {self.HOST}:{self.PORT}")

            while True:
                client_socket, client_ip = self.serveur.accept()
                print(f"Client connecté: {client_ip}")
                self.clients[client_socket] = {"address": client_ip, "spectator": 0, "name": None, "opponent": None}

                threading.Thread(target=self.ecouteRequete, args=(client_socket,), daemon=True).start()
        except Exception as e:
            print("Erreur serveur :", e)
        finally:
            print("Fermeture du serveur...")
            self.serveur.close()
        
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
        print(self.clients)
        print("Client déconnecté :", name)
        
    
    def envoyerReponse(self, client_socket, data):
        message = json.dumps(data) + "\n"
        client_socket.send(message.encode())

    def ecouteRequete(self, client_socket):
        client_file = client_socket.makefile("r")
        
        while True:
            ligne = client_file.readline()
            if not ligne:
                self.deconnexion(client_socket)
                break

            try:
                requete = json.loads(ligne)
            except json.JSONDecodeError:
                print("Format JSON invalide:", ligne)
                continue

            self.traiterRequete(client_socket, requete)

    def traiterRequete(self, client_socket, requete):
        type = requete.get("type")
        data = requete.get("data", {})
        
        if self.clients[client_socket]["opponent"] is not None:
            opponent_socket = self.clients[client_socket]["opponent"]
        
        if type == "JOIN_GAME":
            self.clients[client_socket]["name"] = data['name']
            self.clients[client_socket]["turn"] = False
            self.clients[client_socket]["ready"] = False
            
            print(f"Serveur a accepté un joueur entrant:", self.clients[client_socket]["name"], "à l'addresse ", self.clients[client_socket]["address"])
            self.jumelageJoueurs(client_socket)
            return
        
        elif type == "SHOOT":
            self.envoyerReponse(opponent_socket, requete)
            print(f"Serveur a reçu une requete de tir, envoi au socket adversaire à l'adresse :", 
            self.clients[opponent_socket]["address"])
            return
        
        elif type == "RESULT":
            self.envoyerReponse(opponent_socket, requete)
            return
        
        elif type == "GAME_OVER":
            self.envoyerReponse(opponent_socket, requete)
            return
        
        elif type == "END_TURN":
            self.clients[client_socket]["turn"] = False

            if opponent_socket:
                self.clients[opponent_socket]["turn"] = True
                self.envoyerReponse(opponent_socket, {"type": "YOUR_TURN", "data": {}})
            return
        
        elif type == "READY":
            self.clients[client_socket]["ready"] = True
            opponent = self.clients[client_socket]["opponent"]
            if opponent_socket is None:
                print("Opponent not yet set, skipping this message")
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
            
    def jumelageJoueurs(self, client_socket):
        print("In jumelage")
        for socket_adverse, data in self.clients.items():
            if socket_adverse is client_socket:
                continue
            if data["opponent"] is None:
                self.clients[client_socket]["opponent"] = socket_adverse
                self.clients[socket_adverse]["opponent"] = client_socket
                
                print(f"Jumelage des joueurs "
                        f"{self.clients[client_socket]['name']} "
                        f"et {self.clients[socket_adverse]['name']}")
                
                self.envoyerReponse(client_socket, {"type": "PLACE_BOATS", "data": {}})
                self.envoyerReponse(socket_adverse, {"type": "PLACE_BOATS", "data": {}})
                return 1
            
        print("En attente d'un adversaire...")
        return 0
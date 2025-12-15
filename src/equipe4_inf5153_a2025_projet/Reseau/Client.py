import socket
import json
import threading
import select

class Client:
    # INITIALISATION
    
    def __init__(self, host="127.0.0.1", port=5555):
        self.host = host
        self.port = port
        self.client = None
        self.transfer = None
    
    
    # REQUETES
    
    # un joueur est prêt
    def pret_a_jouer(self):
        self.envoyer_requete({"type": "READY", "data": {}})
    
    # un joueur s'est fait tiré et envoi le résultat à l'adversaire
    def resultat_tir(self, position, resultat, name):
        self.envoyer_requete({"type": "RESULT", "data": {"position": position,"resultat": resultat, "opponent": name}})
        
    # un joueur envoi un tir à l'adversaire
    def tir(self, position):
        self.envoyer_requete({"type": "SHOOT", "data": {"position": position}})
        
    # le joueur a perdu et notifie l'adverse qu'il a gagné
    def fin_partie(self):
        self.envoyer_requete({"type": "GAME_OVER", "data": {}})
        
    # notifie le serveur d'une fin de tour
    def fin_tour(self):
        self.envoyer_requete({"type": "END_TURN", "data": {}})
        
    # un joueur tente de rejoindre une partie / se connecter au serveur
    def rejoindre_partie(self, name):
        self.envoyer_requete({"type": "JOIN_GAME", "data": {"name": name}})

    # un joueur tente de se connecter au serveur et regarder une partie
    def rejoindre_spectateur(self, game_id):
        self.envoyer_requete({"type": "SPECTATE", "data": {"game_id": game_id}})
        
    # un joueur force quit une game pour se déconnecter
    def quitter_partie(self):
        self.envoyer_requete({"type": "QUIT", "data": {}})
        
    # un spectateur quitte la partie regardée
    def arreter_spectate(self):
        self.envoyer_requete({"type": "QUIT_SPECTATE", "data": {}})
        
    # envoi d'un navire placé au serveur pour notifier les spectateurs lors de la phase de placement
    def placer_navire(self, navire_name, position, orientation, name):
        self.envoyer_requete({"type": "PLACE_SHIP", "data": {"ship": navire_name, "position": position, "orientation": orientation,"name": name}})

    # spectateur a besoin du noms des joueurs regardés
    def request_names(self):
        self.envoyer_requete({"type": "GET_NAMES", "data": {}})


    # processus d'envoi de requete
    def envoyer_requete(self, requete):
        try:
            message = json.dumps(requete) + "\n"
            self.client.sendall(message.encode("utf-8"))
        except:
            print("Erreur de requête")

    # LISTEN LOOP

    # écoute et décodage de message json du serveur
    def ecoute(self):
        buffer = ""
        while True:
            try:
                data = self.client.recv(4096).decode("utf-8")
                if not data:
                    break
                
                buffer += data
    
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    if not line.strip():
                        continue
                    
                    msg = json.loads(line)
                    if self.transfer:
                        self.transfer(msg)
    
            except Exception as e:
                print("Erreur dans ecoute:", e)
                break
    
    # associer une fonction d'écoute au client
    def set_transfer(self, callback):
        self.transfer = callback
    
    
    # CONNECTION
    
    # un joueur se connecte au serveur, lancement thread d'écoute
    def connection_serveur(self):
        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.client.connect((self.host, self.port))
        
        thread = threading.Thread(target=self.ecoute, daemon = True)
        thread.start()
        
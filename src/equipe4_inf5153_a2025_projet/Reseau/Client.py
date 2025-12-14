import socket
import json
import threading
import select
import traceback

class Client:
    # INITIALISATION
    
    def __init__(self, host="127.0.0.1", port=5555):
        self.host = host
        self.port = port
        self.client = None
        self.transfer = None
    
    
    # REQUETES
    
    def pretAJouer(self):
        self.envoyerRequete({"type": "READY", "data": {}})
    
    def resultatTir(self, position, resultat, name):
        self.envoyerRequete({"type": "RESULT", "data": {"position": position,"resultat": resultat, "opponent": name}})
        
    def tir(self, position):
        self.envoyerRequete({"type": "SHOOT", "data": {"position": position}})
        
    def finPartie(self):
        self.envoyerRequete({"type": "GAME_OVER", "data": {}})
        
    def finTour(self):
        self.envoyerRequete({"type": "END_TURN", "data": {}})
        
    def rejoindrePartie(self, name):
        self.envoyerRequete({"type": "JOIN_GAME", "data": {"name": name}})

    def rejoindreSpectateur(self, game_id):
        self.envoyerRequete({"type": "SPECTATE", "data": {"game_id": game_id}})
        
    def quitterPartie(self):
        self.envoyerRequete({"type": "QUIT", "data": {}})
        
    def arreterSpectate(self):
        self.envoyerRequete({"type": "QUIT_SPECTATE", "data": {}})
        
    def placerNavire(self, navire_name, position, orientation, name):
        self.envoyerRequete({"type": "PLACE_SHIP", "data": {"ship": navire_name, "position": position, "orientation": orientation,"name": name}})

    def requestNames(self):
        self.envoyerRequete({"type": "GET_NAMES", "data": {}})

    def envoyerRequete(self, requete):
        try:
            message = json.dumps(requete) + "\n"
            self.client.sendall(message.encode("utf-8"))
        except:
            print("Erreur de requête")

    # LISTEN LOOP

    def ecoute(self):
        while True:
            try:
                ready, _, _ = select.select([self.client], [], [], 2)
                
                if not ready:
                    continue
                
                data = self.client.recv(1024)
                
                if not data:
                    print("Erreur du serveur")
                    break
                
                buffer = json.loads(data)
                print("Type buffer:", type(buffer), "Valeur:", buffer)
                if self.transfer is not None:
                    self.transfer(buffer)
                    
            except Exception as e:
                print("Erreur dans ecoute:", e)
                traceback.print_exc()
                break
    
    def set_transfer(self, callback):
        self.transfer = callback
    
    
    # CONNECTION
    
    def connectionServeur(self):
        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.client.connect((self.host, self.port))
        
        thread = threading.Thread(target=self.ecoute, daemon = True)
        thread.start()
        
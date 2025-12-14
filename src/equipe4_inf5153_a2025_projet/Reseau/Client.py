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
    
    def pret_a_jouer(self):
        self.envoyer_requete({"type": "READY", "data": {}})
    
    def resultat_tir(self, position, resultat, name):
        self.envoyer_requete({"type": "RESULT", "data": {"position": position,"resultat": resultat, "opponent": name}})
        
    def tir(self, position):
        self.envoyer_requete({"type": "SHOOT", "data": {"position": position}})
        
    def fin_partie(self):
        self.envoyer_requete({"type": "GAME_OVER", "data": {}})
        
    def fin_tour(self):
        self.envoyer_requete({"type": "END_TURN", "data": {}})
        
    def rejoindre_partie(self, name):
        self.envoyer_requete({"type": "JOIN_GAME", "data": {"name": name}})

    def rejoindre_spectateur(self, game_id):
        self.envoyer_requete({"type": "SPECTATE", "data": {"game_id": game_id}})
        
    def quitter_partie(self):
        self.envoyer_requete({"type": "QUIT", "data": {}})
        
    def arreter_spectate(self):
        self.envoyer_requete({"type": "QUIT_SPECTATE", "data": {}})
        
    def placer_navire(self, navire_name, position, orientation, name):
        self.envoyer_requete({"type": "PLACE_SHIP", "data": {"ship": navire_name, "position": position, "orientation": orientation,"name": name}})

    def request_names(self):
        self.envoyer_requete({"type": "GET_NAMES", "data": {}})

    def envoyer_requete(self, requete):
        try:
            message = json.dumps(requete) + "\n"
            self.client.sendall(message.encode("utf-8"))
        except:
            print("Erreur de requête")

    # LISTEN LOOP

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
    
    def set_transfer(self, callback):
        self.transfer = callback
    
    
    # CONNECTION
    
    def connection_serveur(self):
        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.client.connect((self.host, self.port))
        
        thread = threading.Thread(target=self.ecoute, daemon = True)
        thread.start()
        
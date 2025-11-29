import socket

class Client:
    def __init__(self):
        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    def notifierAdversaire(self, position):
        pass
    
    def sauvegarderCoup(self, position, resultat):
        pass
    
    def verifierStatutAdversaire(self):
        pass
    
    def confirmerDebutPartie(self):
        pass
    
    def envoyerData(self, data):
        self.client.send(data.encode())
        return self.client.recv(1024).decode()
    
    def connectionServeur(self, host="127.0.0.1", port=5555):
        self.client.connect((host, port))
import socket
import threading

class Serveur:
    def __init__(self):
        self.HOST = "127.0.0.1"
        self.PORT = 5555

    def lancer_threading(self):
        t = threading.Thread(target=self.lancer_serveur, daemon=True)
        t.start()

    def lancer_serveur(self):
        serveur = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        serveur.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1) # for socket reuse if not closed properly
        serveur.bind((self.HOST, self.PORT))
        serveur.listen()

        print(f"Serveur en écoute sur {self.HOST}:{self.PORT}")

        conn, addr = serveur.accept()

        while True:
            data = conn.recv(1024)
            if not data:
                break
            print(f"Message reçu: {data.decode()}")
            conn.sendall(b"Serveur OK")
            
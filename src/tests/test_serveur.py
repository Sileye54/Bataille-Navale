import socket
import json
import threading
import time
import pytest

HOST = "127.0.0.1"
PORT = 5555
_recv_buffers = {}

# ---------- helpers ----------

def send(sock, payload):
    sock.sendall((json.dumps(payload) + "\n").encode())


def recv(sock, timeout=2):
    sock.settimeout(timeout)

    buf = _recv_buffers.get(sock, "")
    while "\n" not in buf:
        data = sock.recv(4096)
        if not data:
            raise ConnectionError("Socket closed")
        buf += data.decode()

    line, rest = buf.split("\n", 1)
    _recv_buffers[sock] = rest
    return json.loads(line)


# ---------- fixtures ----------

@pytest.fixture
def player():
    s = socket.socket()
    s.connect((HOST, PORT))
    yield s
    s.close()


@pytest.fixture
def spectator():
    s = socket.socket()
    s.connect((HOST, PORT))
    yield s
    s.close()


# teste que deux joueurs peuvent rejoindre et être jumelés correctement
def test_rejoindre_et_jumelage(player):
    p1 = player
    p2 = socket.socket()
    p2.connect((HOST, PORT))

    send(p1, {"type": "JOIN_GAME", "data": {"name": "Alice"}})
    send(p2, {"type": "JOIN_GAME", "data": {"name": "Bob"}})

    r1 = recv(p1)
    r2 = recv(p2)

    assert r1["type"] == "PLACE_SHIPS"
    assert r2["type"] == "PLACE_SHIPS"

    p2.close()


# teste que lorsque les deux joueurs sont prêts, la partie démarre et le tour est attribué
def test_pret_demarre_partie(player):
    p1 = player
    p2 = socket.socket()
    p2.connect((HOST, PORT))

    try:
        send(p1, {"type": "JOIN_GAME", "data": {"name": "Alice"}})
        send(p2, {"type": "JOIN_GAME", "data": {"name": "Bob"}})

        initial_msgs = []
        for sock in (p1, p2):
            sock.settimeout(0.5)
            try:
                while True:
                    initial_msgs.append(recv(sock, timeout=0.5))
            except (socket.timeout, ConnectionError):
                pass

        send(p1, {"type": "READY", "data": {}})
        send(p2, {"type": "READY", "data": {}})

        all_msgs = []
        for sock in (p1, p2):
            sock.settimeout(1)
            try:
                while True:
                    all_msgs.append(recv(sock, timeout=0.5))
            except (socket.timeout, ConnectionError):
                pass

        types = {m["type"] for m in all_msgs}

        assert "START" in types, "Pas de START trouvé"
        assert "YOUR_TURN" in types, "Pas de YOUR_TURN trouvé"

    finally:
        p1.close()
        p2.close()


# teste que le tir d'un joueur est correctement transmis à l'adversaire
def test_tir_transmis(player):
    p1 = player
    p2 = socket.socket()
    p2.connect((HOST, PORT))

    send(p1, {"type": "JOIN_GAME", "data": {"name": "Alice"}})
    send(p2, {"type": "JOIN_GAME", "data": {"name": "Bob"}})
    recv(p1)
    recv(p2)

    send(p1, {"type": "SHOOT", "data": {"position": [2, 3]}})

    msg = recv(p2)
    assert msg["type"] == "SHOOT"
    assert msg["data"]["position"] == [2, 3]

    p2.close()


# teste que le résultat d'un tir est correctement renvoyé au joueur
def test_resultat_transmis(player):
    p1 = player
    p2 = socket.socket()
    p2.connect((HOST, PORT))

    send(p1, {"type": "JOIN_GAME", "data": {"name": "Alice"}})
    send(p2, {"type": "JOIN_GAME", "data": {"name": "Bob"}})
    recv(p1)
    recv(p2)

    send(p2, {
        "type": "RESULT",
        "data": {
            "position": [4, 5],
            "resultat": "A_L_EAU",
            "opponent": "Alice"
        }
    })

    msg = recv(p1)
    assert msg["type"] == "RESULT"
    assert msg["data"]["resultat"] == "A_L_EAU"

    p2.close()


# teste que le spectateur peut rejoindre une partie et obtenir les noms des joueurs
def test_spectateur_et_recuperation_noms(player, spectator):
    p1 = player
    p2 = socket.socket()
    p2.connect((HOST, PORT))

    send(p1, {"type": "JOIN_GAME", "data": {"name": "Alice"}})
    send(p2, {"type": "JOIN_GAME", "data": {"name": "Bob"}})
    recv(p1)
    recv(p2)

    # le id de la game devrait être 1 comme première partie lancée
    send(spectator, {"type": "SPECTATE", "data": {"game_id": 1}})
    msg = recv(spectator)

    assert msg["type"] == "SPECTATING_OK"

    send(spectator, {"type": "GET_NAMES", "data": {}})
    msg = recv(spectator)

    assert msg["type"] == "GET_NAMES"
    assert msg["data"]["player1"] in ("Alice", "Bob")
    assert msg["data"]["player2"] in ("Alice", "Bob")

    p2.close()
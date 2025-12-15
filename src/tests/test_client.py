import socket
import json
import threading
import time
import pytest

from equipe4_inf5153_a2025_projet.Reseau.Client import Client

HOST = "127.0.0.1"
PORT = 5555


# ---------- helpers ----------

def recv_raw(sock, timeout=2):
    sock.settimeout(timeout)
    data = sock.recv(4096)
    return json.loads(data.decode())


# ---------- fixtures ----------

@pytest.fixture
def client():
    c = Client(HOST, PORT)
    c.connection_serveur()
    yield c
    c.client.close()


@pytest.fixture
def raw_socket():
    s = socket.socket()
    s.connect((HOST, PORT))
    yield s
    s.close()


# teste qu'un joueur peut rejoindre une partie et recevoir PLACE_SHIPS
def test_rejoindre_partie(client, raw_socket):
    messages = []
    client.set_transfer(messages.append)

    client.rejoindre_partie("Alice")
    raw_socket.sendall(
        (json.dumps({"type": "JOIN_GAME", "data": {"name": "Bob"}}) + "\n").encode()
    )

    time.sleep(0.3)

    assert any(m["type"] == "PLACE_SHIPS" for m in messages)


# teste que lorsque les deux joueurs sont prêts, la partie démarre et un joueur reçoit YOUR_TURN
def test_pret_demarre_partie():
    messages1, messages2 = [], []

    # first client
    client1 = Client(HOST, PORT)
    client1.connection_serveur()
    client1.set_transfer(messages1.append)

    # second client
    client2 = Client(HOST, PORT)
    client2.connection_serveur()
    client2.set_transfer(messages2.append)

    try:
        client1.rejoindre_partie("Alice")
        client2.rejoindre_partie("Bob")

        time.sleep(0.2)

        client1.pret_a_jouer()
        client2.pret_a_jouer()

        time.sleep(0.5)

        all_msgs = messages1 + messages2
        types = {m["type"] for m in all_msgs}

        assert "START" in types
        assert any(m["type"] == "YOUR_TURN" for m in all_msgs)

    finally:
        client1.client.close()
        client2.client.close()


# teste que le tir d'un joueur est correctement transmis à l'adversaire
def test_tir_transmis(client, raw_socket):
    messages = []
    client.set_transfer(lambda msg: messages.append(msg))

    send = lambda payload: raw_socket.sendall(
        (json.dumps(payload) + "\n").encode()
    )

    client.rejoindre_partie("Alice")
    send({"type": "JOIN_GAME", "data": {"name": "Bob"}})

    time.sleep(0.2)

    recv_raw(raw_socket)

    client.tir([2, 3])

    msg = recv_raw(raw_socket)
    assert msg["type"] == "SHOOT"
    assert msg["data"]["position"] == [2, 3]


# teste que le résultat d'un tir est correctement renvoyé au joueur
def test_resultat_transmis(client, raw_socket):
    messages = []
    client.set_transfer(lambda msg: messages.append(msg))

    send = lambda payload: raw_socket.sendall(
        (json.dumps(payload) + "\n").encode()
    )

    client.rejoindre_partie("Alice")
    send({"type": "JOIN_GAME", "data": {"name": "Bob"}})

    time.sleep(0.2)

    send({
        "type": "RESULT",
        "data": {
            "position": [4, 5],
            "resultat": "A_L_EAU",
            "opponent": "Alice"
        }
    })

    time.sleep(0.2)

    assert any(
        m["type"] == "RESULT" and m["data"]["resultat"] == "A_L_EAU"
        for m in messages
    )

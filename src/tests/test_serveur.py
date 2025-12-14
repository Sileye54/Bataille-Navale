import socket
import json
import threading
import time
import pytest

from equipe4_inf5153_a2025_projet.Reseau.Serveur import Serveur   # adjust import if needed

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


# ---------- tests ----------

def test_join_and_matchmaking(player):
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


def test_ready_starts_game(player):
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

        # Mark both players as READY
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

        # Assertions
        assert "START" in types, "No START message found"
        assert "YOUR_TURN" in types, "No YOUR_TURN message found"

    finally:
        p1.close()
        p2.close()


def test_shoot_is_forwarded(player):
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


def test_result_is_forwarded(player):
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


def test_spectate_and_get_names(player, spectator):
    p1 = player
    p2 = socket.socket()
    p2.connect((HOST, PORT))

    send(p1, {"type": "JOIN_GAME", "data": {"name": "Alice"}})
    send(p2, {"type": "JOIN_GAME", "data": {"name": "Bob"}})
    recv(p1)
    recv(p2)

    # game_id should be 1 for first game
    send(spectator, {"type": "SPECTATE", "data": {"game_id": 1}})
    msg = recv(spectator)

    assert msg["type"] == "SPECTATING_OK"

    send(spectator, {"type": "GET_NAMES", "data": {}})
    msg = recv(spectator)

    assert msg["type"] == "GET_NAMES"
    assert msg["data"]["player1"] in ("Alice", "Bob")
    assert msg["data"]["player2"] in ("Alice", "Bob")

    p2.close()
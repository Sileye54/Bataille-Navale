# src/tests/conftest.py
import threading
import time
import pytest
from equipe4_inf5153_a2025_projet.Reseau.Serveur import Serveur

@pytest.fixture(scope="session", autouse=True)
def server():
    srv = Serveur()
    t = threading.Thread(target=srv.lancer_serveur, daemon=True)
    t.start()
    time.sleep(0.5)
    yield

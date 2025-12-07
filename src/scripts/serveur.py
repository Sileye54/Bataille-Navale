from equipe4_inf5153_a2025_projet.Reseau.Serveur import Serveur

def main():
    serveur = Serveur()
    print("Lancement du serveur...")
    serveur.lancer_threading()

    try:
        while True:
            pass
    except KeyboardInterrupt:
        print("\nArrêt du serveur.")

if __name__ == "__main__":
    main()

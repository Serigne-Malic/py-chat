
import socket

# Configuration du serveur
adresse = "127.0.0.1"
port = 6000

# Connexion au serveur
client = socket.create_connection((adresse, port))

print("Connecté au serveur !")

lecteur = client.makefile("r", encoding="utf-8")

try:
    while True:

        # Lire une ligne envoyée par le serveur
        ligne = lecteur.readline()

        if not ligne:
            break

        ligne = ligne.rstrip("\r\n")

        # Afficher le message du serveur
        print(ligne, end="\n" if not ligne.endswith(" >") else "")

        # Répondre lorsque le serveur envoie une invite
        if ligne.endswith(" >"):

            try:
                reponse = input()
            except EOFError:
                break

            client.sendall(
                (reponse + "\n").encode("utf-8")
            )

except KeyboardInterrupt:
    print("\nDéconnexion du client.")

except (ConnectionResetError, BrokenPipeError, OSError):
    print("\nConnexion interrompue.")

finally:
    lecteur.close()
    client.close()
    print("Connexion terminée.")

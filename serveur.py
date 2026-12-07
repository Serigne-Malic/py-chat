
import socket
import threading
from datetime import datetime

# Configuration du serveur
adresse = "127.0.0.1"
port = 6000

serveur = socket.create_server((adresse, port))

# Données partagées
conversation = []
clients = {}

# Verrous pour protéger les données partagées
verrou = threading.Lock()
verrous_envoi = {}


# Envoyer un message à un client
def envoyer(client, message):
    with verrou:
        verrou_envoi = verrous_envoi.get(client)

    if verrou_envoi is None:
        return

    try:
        with verrou_envoi:
            client.sendall((message + "\n").encode("utf-8"))
    except (ConnectionResetError, BrokenPipeError, OSError):
        pass


# Ajouter une ligne à la conversation
def ajouter_conversation(message):
    with verrou:
        conversation.append(message)

    print(message)


# Gérer un client
def gerer_client(client, adresse_client):
    pseudo = None
    lecteur = client.makefile("r", encoding="utf-8")

    print("Nouvelle connexion :", adresse_client)

    with verrou:
        verrous_envoi[client] = threading.Lock()

    try:
        # 1. Demander et valider le pseudo
        while True:
            envoyer(client, "Choisissez un pseudo >")

            pseudo = lecteur.readline()

            if not pseudo:
                return

            pseudo = pseudo.strip()

            if pseudo == "":
                envoyer(client, "Pseudo invalide.")
                continue

            break

        # 2. Accueillir le client
        with verrou:
            clients[pseudo] = client

        envoyer(client, f"Bienvenue {pseudo} !")

        ajouter_conversation(
            f"*** {pseudo} s'est connecté(e)"
        )

        # 3. Menu principal
        while True:
            envoyer(
                client,
                "1 : écrire un message   2 : voir la conversation >"
            )

            choix = lecteur.readline()

            if not choix:
                break

            choix = choix.strip()

            # Choix 1 : écrire un message
            if choix == "1":

                envoyer(client, "Votre message >")

                message = lecteur.readline()

                if not message:
                    break

                message = message.strip()

                if message == "":
                    envoyer(client, "Message vide.")
                    continue

                heure = datetime.now().strftime("%H:%M")

                texte = f"[{heure}] {pseudo} : {message}"

                ajouter_conversation(texte)

                envoyer(client, "Message envoyé.")

            # Choix 2 : voir la conversation
            elif choix == "2":

                envoyer(client, "--- conversation ---")

                with verrou:
                    historique = list(conversation)

                if historique:
                    for ligne in historique:
                        envoyer(client, ligne)
                else:
                    envoyer(client, "(vide)")

                envoyer(client, "--- fin ---")

            # Autre choix
            else:
                envoyer(client, "Choix invalide.")

    except (ConnectionResetError, BrokenPipeError, OSError):
        print("Connexion interrompue avec", adresse_client)

    finally:
        if pseudo is not None:

            with verrou:
                clients.pop(pseudo, None)

            ajouter_conversation(
                f"*** {pseudo} s'est déconnecté(e)"
            )

        with verrou:
            verrous_envoi.pop(client, None)

        lecteur.close()
        client.close()


# 4. Démarrage du serveur
print(f"Serveur en écoute sur {adresse}:{port}")

try:
    while True:
        client, adresse_client = serveur.accept()

        thread = threading.Thread(
            target=gerer_client,
            args=(client, adresse_client)
        )

        thread.start()

except KeyboardInterrupt:
    print("\nArrêt du serveur.")

finally:
    serveur.close()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import socket       # API di rete di basso livello (TCP/IP): create_connection, sendall, recv, ecc.
import sys          # Accesso ad argomenti da riga di comando (sys.argv) e gestione uscita (sys.exit)

def get_server_address():
    """
    Richiede all'utente IP e porta del server e valida l'input.
    - Resta in loop finché non ottiene un indirizzo valido.
    - Gestisce Ctrl+C per uscita pulita.
    Ritorna:
        (ip: str, port: int)
    """
    while True:
        try:
            # Chiede l'indirizzo IP del server (stringa). Non valida il formato IP,
            # ma puoi aggiungere un controllo con ipaddress.ip_address(ip) se necessario.
            ip = input("Enter the server IP address: ").strip()
            if not ip:
                print("IP address cannot be empty.")
                continue

            # Chiede la porta come stringa e controlla che sia numerica.
            port_input = input("Enter the server port number: ").strip()
            if not port_input.isdigit():
                print("Port must be a number.")
                continue

            # Converte in int e verifica il range consentito per le porte TCP (1..65535).
            port = int(port_input)
            if not (0 < port < 65536):
                print("Port must be in range 1–65535.")
                continue

            # Input valido: ritorna la tupla (ip, port).
            return (ip, port)

        except KeyboardInterrupt:
            # Se l'utente preme Ctrl+C durante l'input, usciamo in modo pulito con exit code 1.
            print("\nUser interrupted input. Exiting.")
            sys.exit(1)


def main():
    """
    Routine principale del client:
    1) Determina l'indirizzo del server da argv o chiedendolo all'utente.
    2) Legge da disco il file cifrato 'cipher.bin' (deve essere presente nella cwd).
    3) Apre una connessione TCP al server e invia l'intero contenuto del file (sendall).
    4) Riceve il risultato decifrato (di lunghezza ignota) a blocchi da 4096 byte finché il server chiude.
    5) Salva il plaintext in 'plainD.txt'.
    """
    # === 1) Lettura IP/porta da riga di comando, se forniti ===
    # Atteso: python client.py <server_ip> <server_port>
    if len(sys.argv) == 3:
        server_ip = sys.argv[1]
        try:
            # Validazione porta: deve essere intero nel range 1..65535.
            server_port = int(sys.argv[2])
            if not (0 < server_port < 65536):
                raise ValueError
            server_address = (server_ip, server_port)
        except ValueError:
            # Porta non valida negli argomenti → fallback a input interattivo.
            print("Invalid port number in arguments.")
            server_address = get_server_address()
    else:
        # Nessun argomento passato → chiediamo interattivamente.
        server_address = get_server_address()

    # === 2) Caricamento del file cifrato da inviare ===
    # Apriamo 'cipher.bin' in modalità binaria. Il file deve esistere nella directory corrente.
    try:
        with open("cipher.bin", "rb") as f:
            encrypted_data = f.read()
    except FileNotFoundError:
        # Se il file non esiste, informiamo l'utente e terminiamo (niente sys.exit necessario qui).
        print("Error: 'cipher.bin' not found.")
        return
    # (Opzionale) Potresti verificare una dimensione massima per evitare invii troppo grandi.

    # === 3) Connessione al server e invio dati ===
    try:
        # create_connection gestisce internamente la risoluzione DNS e l'apertura del socket TCP.
        # Ritorna un socket già connesso (bloccante). È un context manager, quindi si chiuderà
        # automaticamente a fine blocco 'with'.
        with socket.create_connection(server_address) as sock:
            print(f"Connected to server {server_address[0]}:{server_address[1]}")

            # Invio dell'intero buffer cifrato. sendall() garantisce che tutti i byte vengano
            # messi in trasmissione (o solleva un'eccezione in caso d'errore).
            sock.sendall(encrypted_data)
            print("File 'cipher.bin' sent to the server")

            # === 4) Ricezione del plaintext dal server ===
            # Poiché non conosciamo a priori la lunghezza del dato restituito,
            # leggiamo in un loop finché recv() ritorna b'' (socket chiuso lato server).
            decrypted_data = b""
            while True:
                # Legge in blocchi da 4096 byte. Valore classico; si può adeguare al tuo caso.
                part = sock.recv(4096)
                if not part:
                    # part == b'' → il server ha chiuso la connessione (EOF TCP)
                    break
                decrypted_data += part

            print("Decrypted file received from the server.")

            # === 5) Persistenza su disco del risultato ===
            # Scriviamo il plaintext in 'plainD.txt' in modalità binaria per non alterare i byte.
            with open("plainD.txt", "wb") as f:
                f.write(decrypted_data)
            print("File 'plainD.txt' saved locally.")

    # === Gestione delle eccezioni di rete e generiche ===
    except ConnectionRefusedError:
        # Tipico quando il server non è in esecuzione o non è in ascolto sulla porta indicata.
        print("Error: Connection refused. Ensure the server is running and reachable.")
    except TimeoutError:
        # Nel caso la connessione impieghi troppo tempo e scatti un timeout (se impostato).
        print("Error: Connection timed out. Check network connectivity and server availability.")
    except KeyboardInterrupt:
        # Se l'utente interrompe durante la fase di connessione/trasferimento.
        print("\nOperation interrupted by user.")
    except Exception as e:
        # Qualsiasi altro errore inaspettato: stampiamo il messaggio per diagnosi.
        print(f"Error during connection or data transfer: {e}")


# Entry point del modulo: esegue main() solo se il file è lanciato direttamente (non importato).
if __name__ == "__main__":
    main()

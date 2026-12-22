#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import socketserver     # Framework per implementare server TCP/UDP in modo semplice
import subprocess       # Esegue comandi esterni (qui: openssl)
import os               # Operazioni sul filesystem (existence check, remove, ecc.)

class ClientHandler(socketserver.BaseRequestHandler):
    """
    Gestore per ogni singola connessione in arrivo.
    - socketserver.BaseRequestHandler fornisce:
      * self.request  -> il socket connesso al client
      * self.client_address -> (ip, porta) del client
      * handle() -> metodo invocato per gestire la singola richiesta
    """

    def handle(self):
        """
        Flusso di lavoro:
        1) Riceve dal client un blob cifrato (presumibilmente RSA-OAEP).
        2) Salva il blob su disco (cipher.bin).
        3) Converte in Base64 (cipher64.txt) e poi riconverte in binario (cipher64.bin)
           (passaggi ridondanti ma illustrativi, come nel tuo codice).
        4) Decifra con openssl pkeyutl usando la chiave privata (pub_priv_pair.key).
        5) Legge il testo in chiaro (plainD.txt) e lo rimanda al client.
        6) Pulisce i file temporanei creati.
        """
        # === 1) Ricezione dei dati cifrati dal client ===
        # recv(4096) legge fino a 4096 byte dallo stream TCP. Se i dati superano 4096 byte,
        # dovresti iterare su più recv() finché non raggiungi una condizione di termine
        # (dimensione nota, terminatore, EOF). Qui manteniamo il comportamento del codice originale.
        encrypted_data = self.request.recv(4096)
        print("Encrypted data received (len={} bytes)".format(len(encrypted_data)))

        # === 2) Persistenza su file binario ===
        # Scriviamo i dati così come arrivano su disco. Questo consente di passarli ad openssl.
        # Nota sicurezza: scrivere su disco può lasciare tracce; valutare directory temporanee sicure.
        with open("cipher.bin", "wb") as f:
            f.write(encrypted_data)

        try:
            # === 3) Conversione in Base64 tramite openssl (opzionale/didattico) ===
            # "openssl base64 -in cipher.bin -out cipher64.txt" codifica i byte in testo base64.
            # Utile se devi trasportare i dati su canali solo testuali, ma non necessario per la decifratura.
            subprocess.run(
                ["openssl", "base64", "-in", "cipher.bin", "-out", "cipher64.txt"],
                check=True  # solleva CalledProcessError se exit code != 0
            )
            print("Binary file converted to base64 (cipher64.txt).")

            # === 4) Decodifica dal Base64 al binario (torniamo a bytes originali) ===
            # "openssl base64 -d" decodifica la rappresentazione base64 in un file binario.
            subprocess.run(
                ["openssl", "base64", "-d", "-in", "cipher64.txt", "-out", "cipher64.bin"],
                check=True
            )
            print("Base64-decoded file written as binary (cipher64.bin).")

            # === 5) Decifratura RSA-OAEP del contenuto ===
            # pkeyutl -decrypt con -inkey <chiave_privata> e -pkeyopt rsa_padding_mode:oaep
            # La chiave privata deve essere nel file 'pub_priv_pair.key' e avere permessi adeguati.
            # Nota sicurezza: Tenere le chiavi private fuori dalla working dir, con permessi stretti (600).
            subprocess.run([
                "openssl", "pkeyutl", "-decrypt",
                "-inkey", "pub_priv_pair.key",         # Chiave privata in formato PEM
                "-in", "cipher64.bin",                 # Input cifrato (binario)
                "-out", "plainD.txt",                  # Output in chiaro
                "-pkeyopt", "rsa_padding_mode:oaep"    # Padding OAEP (più sicuro di PKCS#1 v1.5)
            ], check=True)
            print("Decryption successful (plainD.txt created).")

            # === 6) Lettura del plaintext e invio al client ===
            # Apriamo in modalità binaria per non alterare i byte (anche se è presumibilmente testo).
            with open("plainD.txt", "rb") as f:
                decrypted_data = f.read()
                # Inviamo tutto il contenuto in chiaro al client tramite lo stesso socket.
                # Nota: sendall() blocca finché non invia tutti i dati.
                self.request.sendall(decrypted_data)
            print("Decrypted file sent to client ({} bytes).".format(len(decrypted_data)))

        except subprocess.CalledProcessError as e:
            # Gestione errori di openssl: stampa l'eccezione (exit code, cmd, ecc.)
            # In produzione, potresti inviare un messaggio di errore al client o loggare dettagliatamente.
            print("An error occurred while running OpenSSL:", e)

        finally:
            # === 7) Pulizia dei file temporanei ===
            # Manteniamo la logica esistente: rimuoviamo i file intermedi e l'output in chiaro.
            # Nota sicurezza: considera l'uso di tempfile.NamedTemporaryFile(delete=True)
            # e una directory temporanea dedicata con permessi restrittivi.
            for filename in ["cipher.bin", "cipher64.txt", "cipher64.bin", "plainD.txt"]:
                try:
                    if os.path.exists(filename):
                        os.remove(filename)
                except OSError as e:
                    # Non interrompiamo la gestione per errori di cleanup; logghiamo soltanto.
                    print(f"Cleanup warning: unable to remove {filename}: {e}")


if __name__ == "__main__":
    # HOST vuoto = ascolta su tutte le interfacce (0.0.0.0). PORT = 8082.
    # Nota sicurezza: esporre su tutte le interfacce rende accessibile il servizio dall’esterno.
    # Valuta di legare a 127.0.0.1 in ambienti di test o di usare un firewall.
    HOST, PORT = "", 8082

    # TCPServer gestisce le connessioni in modo sequenziale (una alla volta).
    # Per gestire più client contemporaneamente, valuta ThreadingTCPServer o ForkingTCPServer.
    with socketserver.TCPServer((HOST, PORT), ClientHandler) as tcpServer:
        print("Server listening on port", PORT)
        try:
            # serve_forever() entra in loop accettando e servendo nuove connessioni
            tcpServer.serve_forever()
        except KeyboardInterrupt:
            # Interruzione da tastiera (Ctrl+C): uscita pulita.
            print("\nServer interrupted by user")
        except Exception as e:
            # Qualsiasi altra eccezione a livello server: logghiamo l’errore.
            print("Server encountered an error:", e)

        # Nota: il contesto 'with' garantisce la chiusura del socket in uscita dal blocco.

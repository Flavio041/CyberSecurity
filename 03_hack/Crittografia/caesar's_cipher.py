#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Cifrario di Cesare (versione estesa):
- Supporta lettere a-z (case-insensitive) e cifre 0-9 tramite un alfabeto esteso.
- Mantiene il case (maiuscolo/minuscolo) del carattere originale.
- Lascia invariati simboli/spazi/punteggiatura non presenti nell'alfabeto.
- Consente più passaggi di cifratura/decifratura consecutivi.

Nota: Questo NON è sicuro per uso crittografico reale; è solo a scopo didattico.
"""

import sys
import os

# Alfabeto esteso usato per cifrare/decifrare (26 lettere + 10 cifre = 36 simboli)
ALFABETO_ESTESO = "abcdefghijklmnopqrstuvwxyz0123456789"


def cifrario(testo, chiave, modalità):
    """
    Applica un singolo passaggio di cifratura o decifratura al 'testo' usando
    una 'chiave' intera e la 'modalità' ("cript" oppure "decript").

    - Per i caratteri che appartengono all'alfabeto esteso:
        * trova l'indice del carattere (in minuscolo) nell'ALFABETO_ESTESO
        * sposta l'indice di 'chiave' posizioni a destra (cript) o a sinistra (decript)
          usando il modulo per "ciclare" all'interno dell'alfabeto (wrap-around)
        * ricostruisce il carattere cifrato e ripristina il case originale
    - Per i caratteri NON presenti nell'alfabeto (spazi, simboli, accenti, ecc.):
        * li lascia invariati
    """
    risultato = []  # useremo una lista per efficienza in concatenazione

    for char in testo:
        lower = char.lower()  # lavoriamo sempre in minuscolo per cercare nell'alfabeto

        # Se il carattere (in minuscolo) è nel nostro alfabeto, lo trasformiamo
        if lower in ALFABETO_ESTESO:
            # Posizione corrente del carattere nell'alfabeto esteso
            indice = ALFABETO_ESTESO.index(lower)

            # Calcolo del nuovo indice a seconda della modalità
            if modalità == "cript":
                # Cifratura: scorrimento in avanti di 'chiave' posizioni
                nuovo_indice = (indice + chiave) % len(ALFABETO_ESTESO)
            elif modalità == "decript":
                # Decifratura: scorrimento all'indietro di 'chiave' posizioni
                nuovo_indice = (indice - chiave) % len(ALFABETO_ESTESO)
            else:
                # Modalità imprevista: per robustezza potremmo lanciare un errore
                # (nel flusso normale non dovrebbe accadere perché validata da main)
                raise ValueError("Modalità non riconosciuta. Usa 'cript' o 'decript'.")

            # Carattere trasformato (sempre in minuscolo a questo punto)
            nuovo_char = ALFABETO_ESTESO[nuovo_indice]

            # Se l'originale era maiuscolo, ripristiniamo il case
            if char.isupper():
                nuovo_char = nuovo_char.upper()

            # Aggiungiamo il carattere trasformato al risultato
            risultato.append(nuovo_char)
        else:
            # Carattere non gestito dall'alfabeto esteso: lo copiamo così com'è
            risultato.append(char)

    # Convertiamo la lista di caratteri in stringa unica
    return "".join(risultato)


def elabora_testo(testo: str, chiave: int, modalità: str, passaggi: int) -> str:
    """
    Esegue il cifrario per 'passaggi' volte in sequenza sul 'testo'.
    - Se modalità='cript', applica più cifrature successive (equivale a chiave * passaggi).
    - Se modalità='decript', applica più decifrature successive.
    Questo permette di "rafforzare" l'effetto del semplice scorrimento.
    """
    risultato = testo
    for _ in range(passaggi):
        risultato = cifrario(risultato, chiave, modalità)
    return risultato


def chiedi_input(prompt: str, tipo=int, condizione=None, messaggio_errore="Valore non valido."):
    """
    Utility per leggere un input da terminale in modo "sicuro":
    - Converte l'input nel tipo specificato (di default int).
    - Se viene fornita 'condizione', valida il valore (es. lambda x: x >= 1).
    - In caso di errore di conversione o condizione non soddisfatta, ripete la richiesta.
    """
    while True:
        try:
            # Legge input e prova a convertirlo al tipo richiesto (es. int)
            valore = tipo(input(prompt))

            # Se c'è una condizione (funzione che ritorna True/False), verificala
            if condizione and not condizione(valore):
                raise ValueError  # forza il flusso nell'except per riproporre il prompt

            return valore  # valore valido, lo restituiamo
        except ValueError:
            # Conversione fallita o condizione falsa
            print(messaggio_errore)


def main():
    """
    Entry point interattivo dell'applicazione:
    - Mostra un menu per scegliere se inserire testo manualmente o leggerlo da file.
    - Chiede modalità (cript/decript), chiave e numero di passaggi.
    - Esegue l'elaborazione e mostra/salva il risultato.
    """
    print("=== Cifrario di Cesare Avanzato ===")

    while True:
        # Menu principale
        print("\nScegli un'opzione:")
        print("1. Inserisci testo manualmente")
        print("2. Leggi testo da file")
        print("3. Esci")

        # Lettura scelta utente (non forziamo qui un intero: accettiamo stringhe '1','2','3')
        scelta = input("→ ").strip()

        if scelta == "3":
            # Uscita pulita dal programma
            print("Uscita dal programma.")
            break

        # In base alla scelta, otteniamo il testo da elaborare
        if scelta == "1":
            # Inserimento manuale
            testo = input("\nInserisci il testo: ")
        elif scelta == "2":
            # Lettura da file
            percorso = input("\nPercorso del file da leggere: ")
            if not os.path.exists(percorso):
                # Verifica preventiva dell'esistenza del file
                print(" File non trovato.")
                continue
            # Apertura e lettura del file in UTF-8 (gestione base dei caratteri)
            with open(percorso, "r", encoding="utf-8") as f:
                testo = f.read()
            print("Testo caricato dal file.")
        else:
            # Scelta non valida: riproponi menu
            print("Scelta non valida.")
            continue

        # Richiesta modalità operativa, normalizzata in minuscolo
        modalità = input("\nScrivi 'cript' o 'decript': ").lower()
        while modalità not in ["cript", "decript"]:
            # Ciclo finché la modalità non è una delle due consentite
            modalità = input("Modalità non valida. Scrivi 'cript' o 'decript': ").lower()

        # Richiesta della chiave (intero). Non viene imposta una soglia: accetta positivi/negativi.
        chiave = chiedi_input("Inserisci la chiave (numero intero): ", int)

        # Numero di passaggi, deve essere >= 1 (validato dalla lambda)
        passaggi = chiedi_input("Quanti passaggi vuoi eseguire (>=1)? ",
                                int,
                                lambda x: x >= 1,
                                "Inserisci un intero maggiore o uguale a 1.")

        # Esecuzione della trasformazione vera e propria
        risultato = elabora_testo(testo, chiave, modalità, passaggi)

        # Output a video
        print(f"\nRisultato finale ({modalità} con {passaggi} passaggi):\n")
        print(risultato)

        # Opzione di salvataggio del risultato su file
        salva = input("\nVuoi salvare il risultato su file? (s/n): ").lower()
        if salva == "s":
            out_file = input("Nome del file di output (es. output.txt): ")
            # Scrittura del risultato in UTF-8
            with open(out_file, "w", encoding="utf-8") as f:
                f.write(risultato)
            print(f"Risultato salvato in '{out_file}'.")

        # Chiede se proseguire con un'altra operazione o terminare
        continua = input("\nVuoi eseguire un'altra operazione? (s/n): ").lower()
        if continua != "s":
            print("Fine del programma.")
            break


if __name__ == "__main__":
    # Avvio protetto: intercettiamo Ctrl+C per un'uscita elegante
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nInterruzione da tastiera. Uscita dal programma.")
        sys.exit(0)


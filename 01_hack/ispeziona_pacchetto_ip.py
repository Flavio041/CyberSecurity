#ispeziona_pacchetto_ip.py
from scapy.all import IP, ls

# Imposta il dominio di destinazione
dest_ip = "www.ansa.it"

# Crea il pacchetto di livello IP (risolve automaticamente il dominio via DNS)
ip_layer = IP(dst=dest_ip)

# --- SIGNIFICATO DEI CAMPI DELL'INTESTAZIONE (HEADER IPv4) ---
# version : Versione del protocollo (4 = IPv4).
# ihl     : Internet Header Length, lunghezza dell'intestazione (calcolata all'invio).
# tos     : Type of Service, priorità del traffico (0 = traffico standard).
# len     : Lunghezza totale del pacchetto in byte (calcolata all'invio).
# id      : Identificativo univoco del pacchetto (utile per riassemblare frammenti).
# flags   : Indicatori di controllo per gestire la frammentazione in rete.
# frag    : Fragment Offset, posizione del frammento rispetto al pacchetto originale.
# ttl     : Time To Live, numero massimo di router attraversabili (64 è standard su Linux).
# proto   : Protocollo trasportato (es. 1=ICMP, 6=TCP, 17=UDP; 0=nessuno/hopopt).
# chksum  : Checksum, codice di controllo per verificare l'integrità dell'header.
# src     : Indirizzo IP sorgente (rilevato in automatico dalla tua scheda di rete).
# dst     : Indirizzo IP di destinazione.
# options : Opzioni aggiuntive dell'intestazione IP (solitamente vuoto).

# Stampa a schermo la struttura e i valori predefiniti dell'header IP
ls(ip_layer)

# Stampa l'indirizzo IP numerico risolto e il riassunto del pacchetto
print("Destination =", ip_layer.dst)
print("Summary =", ip_layer.summary())

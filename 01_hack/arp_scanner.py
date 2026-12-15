

from scapy.all import ARP, Ether, srp

def scan_network(ip_range: str, interface: str = "eth0", timeout: int = 2) -> None:
"""Invia richieste ARP in broadcast per individuare dispositivi attivi sulla LAN."""
# Indirizzo MAC di broadcast: tutti i dispositivi sulla rete locale riceveranno il frame
broadcast = "FF:FF:FF:FF:FF:FF"


    
        

    
# Crea il livello Ethernet (Livello 2 - Data Link) impostando il MAC di destinazione
ether_layer = Ether(dst=broadcast)

# Crea il pacchetto ARP (Livello 2/3) chiedendo chi possiede ciascun IP nel range indicato
arp_layer = ARP(pdst=ip_range)

# Incapsula il livello ARP dentro il frame Ethernet tramite l'operatore '/' di Scapy
packet = ether_layer / arp_layer

# Invia i pacchetti a Livello 2 (srp = send and receive packets) sull'interfaccia specificata
# ans = coppie (pacchetto inviato, risposta ricevuta)
# unans = pacchetti senza risposta entro il timeout
ans, _ = srp(packet, iface=interface, timeout=timeout, verbose=False)

print("Dispositivi trovati:")
print("-" * 35)

# Scorre tutte le risposte ricevute
for _, rcv in ans:
    # Estrae l'indirizzo IP del mittente dalla risposta ARP
    ip = rcv[ARP].psrc
    # Estrae l'indirizzo MAC del mittente dal frame Ethernet di risposta
    mac = rcv[Ether].src
    print(f"IP = {ip}\tMAC = {mac}")

if __name__ == "__main__":
# Intervallo di indirizzi IP della sottorete locale (254 host teorici)
target_range = "192.168.182.0/24"
# Nome dell'interfaccia di rete (es. eth0, wlan0, enp3s0)
network_iface = "eth0"


    
        

    
scan_network(target_range, interface=network_iface, timeout=2)
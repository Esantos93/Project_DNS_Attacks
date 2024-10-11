class Victim:

    ip_adress: str
    port: int
    username: str
    hostname: str

    def __init__(self, ip_adress: str, port: int) -> None:
        self.ip_adress = ip_adress
        self.port = port

from objects.Victim import Victim


class QueriesManager:

    victims: dict[str, Victim]

    def __init__(self) -> None:
        self.victims = {}

    def start(self, host: str = "localhost", port: int = 53) -> None:
        return None

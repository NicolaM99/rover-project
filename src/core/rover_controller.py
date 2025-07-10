import logging
from typing import Any

class RoverController:
    """Controller principale del rover."""
    def __init__(self, config: dict) -> None:
        self.config = config
        self.logger = logging.getLogger("RoverController")
        self.logger.info("RoverController inizializzato.")

    def move(self, direction: str, speed: float) -> None:
        """Muove il rover nella direzione specificata."""
        self.logger.info(f"Movimento: {direction}, velocità: {speed}")
        # TODO: implementazione movimento

    def stop(self) -> None:
        """Ferma il rover."""
        self.logger.info("Rover fermato.")
        # TODO: implementazione stop 
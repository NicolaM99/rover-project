import logging
from typing import Tuple

class Navigation:
    """Modulo di navigazione autonoma."""
    def __init__(self, config: dict) -> None:
        self.config = config
        self.logger = logging.getLogger("Navigation")
        self.logger.info("Navigation inizializzato.")

    def goto(self, position: Tuple[float, float]) -> None:
        """Invia il rover a una posizione specifica."""
        self.logger.info(f"Navigazione verso: {position}")
        # TODO: implementazione navigazione 
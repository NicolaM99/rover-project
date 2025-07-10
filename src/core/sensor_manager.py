import logging
from typing import Dict, Any

class SensorManager:
    """Gestione dei sensori del rover."""
    def __init__(self, config: dict) -> None:
        self.config = config
        self.logger = logging.getLogger("SensorManager")
        self.logger.info("SensorManager inizializzato.")

    def read_all(self) -> Dict[str, Any]:
        """Legge tutti i sensori e restituisce i valori."""
        self.logger.debug("Lettura sensori in corso...")
        # TODO: implementazione lettura sensori
        return {} 
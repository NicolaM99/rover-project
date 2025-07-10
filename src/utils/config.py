import yaml
import logging
from typing import Any

class Config:
    """Gestione configurazione YAML."""
    def __init__(self, path: str) -> None:
        self.logger = logging.getLogger("Config")
        self.path = path
        self.data = self.load()

    def load(self) -> Any:
        self.logger.info(f"Caricamento configurazione da {self.path}")
        with open(self.path, 'r') as f:
            return yaml.safe_load(f) 
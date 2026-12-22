import logging
from typing import List, Tuple


class PathPlanning:
    """Modulo di path planning (es. A*)."""
    def __init__(self) -> None:
        self.logger = logging.getLogger("PathPlanning")
        self.logger.info("PathPlanning inizializzato.")

    def plan(
        self, start: Tuple[float, float], goal: Tuple[float, float]
    ) -> List[Tuple[float, float]]:
        """Calcola un percorso dal punto di partenza a quello di arrivo."""
        self.logger.info(f"Pianificazione percorso: {start} → {goal}")
        # TODO: implementazione algoritmo A*
        return []

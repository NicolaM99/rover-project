"""Autonomous navigation module delegating safe motion to RoverController."""

from __future__ import annotations

import logging
import math
from typing import Any, Dict, Optional, Tuple

from core.rover_controller import RoverController


class Navigation:
    """Modulo di navigazione autonoma."""

    def __init__(
        self,
        config: Optional[Dict[str, Any]] = None,
        controller: Optional[RoverController] = None,
    ) -> None:
        self.config = config or {}
        self.controller = controller
        self.target: Optional[Tuple[float, float]] = None
        self.logger = logging.getLogger("Navigation")
        self.logger.info("Navigation inizializzato.")

    def goto(self, position: Tuple[float, float]) -> Tuple[float, float]:
        """Imposta una posizione target valida (x, y) per la navigazione."""
        if len(position) != 2:
            raise ValueError("position must be a 2-tuple (x, y)")
        x, y = float(position[0]), float(position[1])
        if not (math.isfinite(x) and math.isfinite(y)):
            raise ValueError(f"position coordinates must be finite, got {position!r}")
        self.target = (x, y)
        self.logger.info("Navigazione verso: %s", self.target)
        return self.target

    def step(self, cruise_speed: float = 0.5) -> Dict[str, Any]:
        """Esegue un passo di navigazione sicura tramite il RoverController."""
        if self.controller is None:
            raise RuntimeError("Navigation requires a RoverController to execute steps.")
        return self.controller.step_autonomous(cruise_speed=cruise_speed)

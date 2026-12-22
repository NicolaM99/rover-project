"""Sensor aggregation manager with structured fault/timeout reporting."""

from __future__ import annotations

import logging
from typing import Any, Dict, Optional

from hardware.sensor_drivers import SensorDrivers, SensorReadingError, SensorTimeoutError


class SensorManager:
    """Gestione dei sensori del rover con gestione strutturata di timeout ed errori."""

    def __init__(
        self,
        config: Optional[Dict[str, Any]] = None,
        driver: Optional[SensorDrivers] = None,
    ) -> None:
        self.config = config or {}
        self.driver = driver if driver is not None else SensorDrivers(self.config)
        self.logger = logging.getLogger("SensorManager")
        self.last_reading: Dict[str, Any] = {
            "ultrasonic_cm": None,
            "ok": False,
            "error": None,
        }
        self.logger.info("SensorManager inizializzato.")

    def read_all(self, timeout_s: Optional[float] = None) -> Dict[str, Any]:
        """Legge tutti i sensori e restituisce telemetria strutturata."""
        self.logger.debug("Lettura sensori in corso...")
        try:
            distance = self.driver.read_ultrasonic(timeout_s=timeout_s)
            reading = {
                "ultrasonic_cm": distance,
                "ok": True,
                "error": None,
            }
        except (SensorTimeoutError, SensorReadingError, Exception) as exc:
            self.logger.warning("Errore lettura sensori: %s", exc)
            reading = {
                "ultrasonic_cm": None,
                "ok": False,
                "error": str(exc),
            }
        self.last_reading = reading
        return dict(reading)

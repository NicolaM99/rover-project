"""Camera handler with injectable hardware abstraction."""

from __future__ import annotations

import logging
from typing import Any, Optional

from hardware.interfaces import CameraProtocol, MockCamera


class CameraHandler:
    """Gestione della Camera Pi con supporto mock headless."""

    def __init__(
        self,
        camera_index: int = 0,
        camera: Optional[CameraProtocol] = None,
    ) -> None:
        self.logger = logging.getLogger("CameraHandler")
        self.camera_index = camera_index
        self.camera: CameraProtocol = camera if camera is not None else MockCamera()
        self.logger.info("CameraHandler inizializzato (index=%d).", camera_index)

    def capture(self) -> Any:
        """Cattura un'immagine dalla camera."""
        self.logger.debug("Cattura immagine...")
        return self.camera.capture()

    def close(self) -> None:
        """Rilascia la risorsa camera."""
        self.camera.close()

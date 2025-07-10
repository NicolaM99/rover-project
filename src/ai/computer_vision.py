import logging
import cv2
from typing import Any

class ComputerVision:
    """Modulo di computer vision."""
    def __init__(self, camera_index: int = 0) -> None:
        self.logger = logging.getLogger("ComputerVision")
        self.camera_index = camera_index
        self.cap = cv2.VideoCapture(camera_index)
        self.logger.info("ComputerVision inizializzato.")

    def get_frame(self) -> Any:
        """Restituisce un frame dalla camera."""
        ret, frame = self.cap.read()
        if not ret:
            self.logger.error("Impossibile leggere dalla camera.")
            return None
        return frame 
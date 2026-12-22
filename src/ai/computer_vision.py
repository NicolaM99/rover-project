"""Computer vision module with lazy OpenCV loading and camera injection."""

from __future__ import annotations

import logging
from typing import Any, Optional

from hardware.interfaces import CameraProtocol, MockCamera


class ComputerVision:
    """Modulo di computer vision isolato dall'hardware fisico."""

    def __init__(
        self,
        camera_index: int = 0,
        camera: Optional[CameraProtocol] = None,
        use_opencv: bool = False,
    ) -> None:
        self.logger = logging.getLogger("ComputerVision")
        self.camera_index = camera_index
        self._cap: Any = None
        self.camera: Optional[CameraProtocol] = camera

        if self.camera is None:
            if use_opencv:
                try:
                    import cv2  # type: ignore[import-not-found]
                except ImportError as exc:
                    raise RuntimeError(
                        "OpenCV (cv2) is required when use_opencv=True."
                    ) from exc
                self._cap = cv2.VideoCapture(camera_index)
            else:
                self.camera = MockCamera()

        self.logger.info("ComputerVision inizializzato.")

    def get_frame(self) -> Any:
        """Restituisce un frame dalla camera iniettata o da OpenCV."""
        if self.camera is not None:
            frame = self.camera.capture()
            if frame is None:
                self.logger.error("Impossibile leggere dalla camera.")
            return frame

        if self._cap is None:
            self.logger.error("Camera non inizializzata.")
            return None

        ret, frame = self._cap.read()
        if not ret:
            self.logger.error("Impossibile leggere dalla camera.")
            return None
        return frame

    def close(self) -> None:
        """Rilascia la camera in modo sicuro."""
        if self.camera is not None:
            self.camera.close()
        if self._cap is not None:
            self._cap.release()
            self._cap = None

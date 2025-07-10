# Architettura Tecnica

## Componenti principali

- **Raspberry Pi 4**: computer di bordo
- **Camera Pi**: computer vision
- **Sensori ultrasonici**: obstacle avoidance
- **Motori stepper**: movimento preciso
- **Comunicazione WiFi**: controllo remoto
- **Flask**: web interface
- **OpenCV**: computer vision
- **Threading**: operazioni concorrenti

## Schema a blocchi

- src/core: logica principale e controllo rover
- src/ai: visione artificiale e pianificazione
- src/communication: interfacce di comunicazione
- src/hardware: driver hardware
- src/utils: utilità e configurazione

## Flussi principali

1. Input da sensori → Gestione sensori → Decisione navigazione
2. Input utente (web/API) → Rover controller
3. Output video → Web interface

## Tecnologie

- Python 3.9+, Flask, OpenCV, NumPy, SQLite, WebSockets, Pytest, Sphinx

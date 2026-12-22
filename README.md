![Autonomous Rover — Modular Raspberry Pi 4 rover with OpenCV obstacle avoidance](docs/assets/cover.svg)

# Rover Autonomo - Progetto Agile

## Descrizione

Progetto per la realizzazione di un rover autonomo, modulare e controllabile da remoto, sviluppato secondo metodologia agile con prototipazione rapida e iterazioni incrementali.

## Caratteristiche principali

- Controllo manuale e autonomo
- Computer vision e obstacle avoidance
- Interfaccia web responsive
- API REST documentata
- Logging strutturato e configurazione YAML
- Compatibilità Raspberry Pi 4

## Requisiti

- Python 3.10+ (sviluppo e test headless/CI verificati su Python 3.11/3.12)
- Per esecuzione su hardware reale: Raspberry Pi 4, Camera Pi, sensori ultrasonici, motori stepper, connessione WiFi

## Setup rapido

```bash
bash scripts/setup.sh
```

## Test Headless (Simulati) vs Hardware Reale

I driver hardware (`src/hardware/interfaces.py`) espongono protocolli astratti (`MotorDriverProtocol`, `UltrasonicSensorProtocol`, `CameraProtocol`) con implementazioni mock deterministiche (`MockMotorDriver`, `MockUltrasonicSensor`, `MockCamera`).

- **Test headless / CI (senza Raspberry Pi):** verifica validazione configurazioni YAML, clamping velocità/sterzata, fail-safe motor stop (su eccezione, disconnessione, shutdown ed emergency stop), timeout sensori, obstacle avoidance sintetico ed endpoint REST Flask:
  ```bash
  pip install -r requirements.txt
  ruff check src tests
  pytest -v tests/
  ```
- **Hardware reale (Raspberry Pi 4):** i test automatici in CI **non** accedono a GPIO, motori fisici o camera reale; il collegamento ai driver fisici (A4988 / HC-SR04 / Pi Camera) richiede validazione dedicata su banco prova hardware.
- **Sicurezza configurazione:** la password WiFi nei file YAML può essere sovrascritta via variabile d'ambiente `ROVER_WIFI_PASSWORD`, e `web_interface/app.py` si avvia di default su `127.0.0.1` con `debug=False` (configurabile tramite `ROVER_HOST`, `ROVER_PORT`, `ROVER_DEBUG`).

## Documentazione

- Architettura: `docs/architecture.md`
- Specifiche hardware: `docs/hardware-specs.md`
- API: `docs/api-documentation.md`
- Manuale utente: `docs/user-manual.md`

## Struttura del progetto

Vedi `docs/architecture.md` per dettagli.

## Licenza

MIT

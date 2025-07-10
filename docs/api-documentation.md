# Documentazione API

## REST API

- `GET /status` - Stato rover (batteria, connessione, posizione)
- `POST /move` - Comando movimento manuale
- `POST /navigate` - Navigazione autonoma verso coordinate
- `GET /video` - Stream video
- `GET /logs` - Log eventi

## WebSocket

- `/ws/control` - Controllo in tempo reale
- `/ws/telemetry` - Telemetria live

## Autenticazione

- API key (configurabile)

## Esempi d'uso

Vedi `docs/user-manual.md`.

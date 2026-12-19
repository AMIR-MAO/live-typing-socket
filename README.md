# Live Typing Socket — Real-time Input Synchronisation

A small real-time system that synchronises typing from a **controller** to a
consenting **client** over Socket.IO. Text typed in the controller web page is
sent as an array of single-character operations through a NestJS gateway; the
Python client receives those operations and types them on the local machine.

```
Controller (browser) --sendArray--> NestJS gateway --operations--> Client (Python)
        role=controller                                   role=client
```

## Components

| Part | Path | Stack |
|---|---|---|
| Gateway server | `server/` | NestJS + Socket.IO (TypeScript) |
| Controller | `controller/index.html` | Plain HTML/JS + Socket.IO client |
| Client | `client/client.py` | Python + python-socketio + PyAutoGUI |

## How it works

1. Each side connects with a `role` query parameter (`controller` or `client`)
   and joins the matching Socket.IO room.
2. The controller emits `sendArray` with an array of single-character strings.
   Control characters: `+` = Enter, ` ` = Space, `*` = toggle delete mode
   (in delete mode the client presses Backspace).
3. The gateway forwards the array to the `clients` room as `operations`.
4. The client queues operations and types them locally with PyAutoGUI.

## Run it

Server (default port 34678, override with `PORT`):

```bash
cd server && npm install && npm run start:dev
```

Controller: open `controller/index.html` in a browser (it connects to
`http://localhost:34678`; edit `SERVER_URL` in the file if needed).

Client:

```bash
cd client && pip install -r requirements.txt
python client.py --server http://localhost:34678 --allow-typing
```

`--allow-typing` is required: without it the client only prints received
operations (dry-run). The client also asks for explicit confirmation before
typing anything.

## Ethics and consent

This tool types on the machine it runs on, so it must only ever be run:

- on your own machine, or
- on a machine whose owner has given clear, informed consent,

for legitimate purposes such as accessibility assistance, paired demonstrations,
remote support with consent, or synchronising input between your own devices.
It is **not** a keylogger: it does not record, store, or transmit keystrokes
from the client machine. It has no stealth mode, no persistence, and no
auto-start behaviour; it runs in the foreground and stops with Ctrl+C.
Do not use it to impersonate another person, complete assessments for someone
else, or control a device without its owner's knowledge.

## Licence

MIT — see `LICENSE`.

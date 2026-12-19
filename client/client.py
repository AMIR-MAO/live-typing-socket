"""Consenting client for Live Typing Socket.

Receives single-character typing operations from the gateway and types them
locally with PyAutoGUI. Runs in the foreground only, with explicit consent:
typing is disabled unless --allow-typing is passed AND confirmed interactively.
No keystrokes are recorded or transmitted from this machine.
"""

import argparse
import queue
import sys

import socketio

operation_queue: "queue.Queue[str]" = queue.Queue()
delete_mode = False
allow_typing = False

sio = socketio.Client(reconnection_attempts=5, reconnection_delay=3)


@sio.event
def connect():
    print(f"Connected (sid={sio.sid})")


@sio.event
def disconnect():
    print("Disconnected")


@sio.on("operations")
def on_operations(data):
    if not isinstance(data, list):
        return
    for op in data:
        if isinstance(op, str) and len(op) == 1:
            operation_queue.put(op)
    drain_queue()


def drain_queue():
    global delete_mode
    while not operation_queue.empty():
        op = operation_queue.get()
        if op == "*":
            delete_mode = not delete_mode
            if delete_mode and allow_typing:
                import pyautogui

                pyautogui.press("backspace")
            continue
        if not allow_typing:
            print(f"[dry-run] would type: {op!r}")
            continue
        import pyautogui

        if op == "+":
            pyautogui.press("enter")
        elif op == " ":
            pyautogui.press("space")
        else:
            pyautogui.write(op)


def main():
    global allow_typing
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--server", default="http://localhost:34678")
    parser.add_argument(
        "--allow-typing",
        action="store_true",
        help="actually type received operations on this machine",
    )
    args = parser.parse_args()

    if args.allow_typing:
        answer = input(
            "This will type text received from the controller on THIS machine. "
            "Only continue on your own machine or with the owner's consent. "
            "Type 'yes' to continue: "
        )
        if answer.strip().lower() != "yes":
            print("Aborted.")
            sys.exit(1)
        allow_typing = True

    sio.connect(args.server, query_params={"role": "client"}, transports=["websocket"])
    print("Waiting for operations. Ctrl+C to stop.")
    try:
        sio.wait()
    except KeyboardInterrupt:
        print("\nStopping.")
    finally:
        if sio.connected:
            sio.disconnect()


if __name__ == "__main__":
    main()

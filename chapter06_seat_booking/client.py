"""Client for the seat booking server.

python client.py list
python client.py book 5 Ayesha
python client.py cancel 5 Ayesha
"""
import argparse
import json
import socket


def send(request, host="127.0.0.1", port=9999):
    with socket.create_connection((host, port), timeout=10) as connection:
        with connection.makefile("rw", encoding="utf-8") as stream:
            stream.write(json.dumps(request) + "\n")
            stream.flush()
            return json.loads(stream.readline())


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=9999)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("list", help="show free seats")
    for action in ("book", "cancel"):
        command = actions.add_parser(action)
        command.add_argument("seat", type=int)
        command.add_argument("name")
    args = parser.parse_args()

    request = {"action": args.action}
    if args.action != "list":
        request.update(seat=args.seat, name=args.name)
    try:
        reply = send(request, args.host, args.port)
    except OSError as error:
        raise SystemExit(f"Cannot reach the server: {error}")

    if "free" in reply:
        print("Free seats:", ", ".join(map(str, reply["free"])) or "none")
    else:
        print(reply["message"])
    raise SystemExit(0 if reply["ok"] else 1)


if __name__ == "__main__":
    main()

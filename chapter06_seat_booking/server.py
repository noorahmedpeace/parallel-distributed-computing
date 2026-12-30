"""Seat booking server for one bus. Handles many clients at the same time.

Each request and each reply is one line of JSON.
"""
import argparse
import json
import socketserver
import threading


class Bus:
    def __init__(self, seats=20):
        self.seats = {number: None for number in range(1, seats + 1)}
        self.lock = threading.Lock()

    def free_seats(self):
        with self.lock:
            return [number for number, name in self.seats.items() if name is None]

    def book(self, seat, name):
        # Checking and saving happen under one lock. Without it, two clients
        # could both see the seat as free and both get it.
        with self.lock:
            if seat not in self.seats:
                return {"ok": False, "message": f"Seat {seat} does not exist"}
            if self.seats[seat] is not None:
                return {"ok": False, "message": f"Seat {seat} is already booked"}
            self.seats[seat] = name
            return {"ok": True, "message": f"Seat {seat} booked for {name}"}

    def cancel(self, seat, name):
        with self.lock:
            if seat not in self.seats or self.seats[seat] != name:
                return {"ok": False, "message": f"{name} has no booking on seat {seat}"}
            self.seats[seat] = None
            return {"ok": True, "message": f"Seat {seat} cancelled"}


def handle_request(bus, line):
    try:
        request = json.loads(line)
        action = request["action"]
        if action == "list":
            return {"ok": True, "free": bus.free_seats()}
        if action in ("book", "cancel"):
            seat = int(request["seat"])
            name = str(request["name"]).strip()
            if not name:
                return {"ok": False, "message": "Name is required"}
            return getattr(bus, action)(seat, name)
        return {"ok": False, "message": f"Unknown action: {action}"}
    except (ValueError, KeyError, TypeError):
        return {"ok": False, "message": "Bad request"}


class BookingHandler(socketserver.StreamRequestHandler):
    timeout = 10  # drop a client that connects and stays silent

    def handle(self):
        try:
            line = self.rfile.readline(4096)
        except TimeoutError:
            return
        reply = handle_request(self.server.bus, line)
        self.wfile.write((json.dumps(reply) + "\n").encode())
        print(f"{self.client_address[0]}:{self.client_address[1]} -> {reply}", flush=True)


class BookingServer(socketserver.ThreadingTCPServer):
    """ThreadingTCPServer starts one thread for every client."""
    daemon_threads = True
    request_queue_size = 50

    def __init__(self, address, bus):
        super().__init__(address, BookingHandler)
        self.bus = bus


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=9999)
    parser.add_argument("--seats", type=int, default=20)
    args = parser.parse_args()
    with BookingServer((args.host, args.port), Bus(args.seats)) as server:
        print(f"Booking server on {args.host}:{args.port} (Ctrl+C to stop)", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("Server stopped")


if __name__ == "__main__":
    main()

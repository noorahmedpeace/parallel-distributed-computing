"""Thirty customers try to book the same seat at the same moment.

Start server.py first, then run this file. Exactly one customer must win.
"""
import argparse
import threading
from concurrent.futures import ThreadPoolExecutor

from client import send

CUSTOMERS = 30


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=9999)
    parser.add_argument("--seat", type=int, default=7)
    args = parser.parse_args()
    start_together = threading.Barrier(CUSTOMERS)

    def customer(number):
        start_together.wait()
        return send({"action": "book", "seat": args.seat, "name": f"Customer {number}"},
                    port=args.port)

    with ThreadPoolExecutor(CUSTOMERS) as pool:
        replies = list(pool.map(customer, range(1, CUSTOMERS + 1)))

    winners = [reply["message"] for reply in replies if reply["ok"]]
    print(f"{CUSTOMERS} customers asked for seat {args.seat}")
    print(f"Booked: {len(winners)}, refused: {CUSTOMERS - len(winners)}")
    print(*(winners or ["Seat was already taken before the demo started"]))


if __name__ == "__main__":
    main()

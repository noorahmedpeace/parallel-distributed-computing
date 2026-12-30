import sys
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for folder in ROOT.glob("chapter*"):
    sys.path.insert(0, str(folder))

import app as timetable
from client import send
from make_data import make_data
from sales_report import run_parallel, run_serial, summarise_route
from server import BookingServer, Bus


class SalesReport(unittest.TestCase):
    def test_known_totals(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "test.csv"
            path.write_text("month,seats,price,status\n2026-01,2,100,paid\n"
                            "2026-02,1,100,paid\n2026-02,4,100,cancelled\n")
            result = summarise_route(path)
        self.assertEqual((result["seats"], result["revenue"], result["cancelled"]), (3, 300, 1))
        self.assertEqual(result["by_month"], {"2026-01": 200, "2026-02": 100})

    def test_parallel_equals_serial(self):
        with tempfile.TemporaryDirectory() as folder:
            paths = make_data(200, Path(folder))
            self.assertEqual(run_serial(paths), run_parallel(paths, 2))


class SeatBooking(unittest.TestCase):
    def setUp(self):
        self.server = BookingServer(("127.0.0.1", 0), Bus(10))
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()

    def ask(self, action, **values):
        return send({"action": action, **values}, port=self.port)

    def test_one_winner_per_seat(self):
        with ThreadPoolExecutor(20) as pool:
            replies = list(pool.map(lambda n: self.ask("book", seat=7, name=f"C{n}"), range(20)))
        self.assertEqual(sum(reply["ok"] for reply in replies), 1)
        self.assertNotIn(7, self.ask("list")["free"])

    def test_cancel_only_own_seat(self):
        self.ask("book", seat=1, name="Ayesha")
        self.assertFalse(self.ask("cancel", seat=1, name="Bilal")["ok"])
        self.assertTrue(self.ask("cancel", seat=1, name="Ayesha")["ok"])
        self.assertIn(1, self.ask("list")["free"])

    def test_bad_requests(self):
        self.assertFalse(self.ask("book", seat=99, name="Ayesha")["ok"])
        self.assertFalse(self.ask("book", seat="x", name="Ayesha")["ok"])
        self.assertFalse(self.ask("fly")["ok"])


class Timetable(unittest.TestCase):
    def setUp(self):
        self.web = timetable.app.test_client()

    def test_search(self):
        trips = self.web.get("/api/trips?from=karachi&to=hyderabad").get_json()
        self.assertEqual([trip["id"] for trip in trips], [1, 2])

    def test_pages(self):
        self.assertIn(b"Rs 5,800", self.web.get("/").data)
        self.assertIn(b"No bus on this route", self.web.get("/?from=Quetta&to=Lahore").data)
        self.assertEqual(self.web.get("/api/trips/999").status_code, 404)
        self.assertEqual(self.web.get("/health").get_json(), {"status": "ok"})


if __name__ == "__main__":
    unittest.main()

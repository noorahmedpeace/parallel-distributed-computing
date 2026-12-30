"""Create one ticket-sales CSV per bus route (sample data, same every time)."""
import csv
import random
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"

# route -> usual ticket price in rupees
ROUTES = {
    "karachi-hyderabad": 900,
    "karachi-sukkur": 2400,
    "karachi-multan": 4200,
    "karachi-lahore": 5800,
    "lahore-islamabad": 2100,
    "lahore-multan": 1900,
    "islamabad-peshawar": 1100,
    "quetta-karachi": 3600,
}
MONTHS = [f"2026-{month:02d}" for month in range(1, 13)]


def make_data(rows_per_route, folder=DATA_DIR):
    folder.mkdir(parents=True, exist_ok=True)
    rng = random.Random(3)
    paths = []
    for route, price in ROUTES.items():
        path = folder / f"{route}.csv"
        with path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["month", "seats", "price", "status"])
            for _ in range(rows_per_route):
                status = "cancelled" if rng.random() < 0.08 else "paid"
                writer.writerow([rng.choice(MONTHS), rng.randint(1, 4), price, status])
        paths.append(path)
    return paths

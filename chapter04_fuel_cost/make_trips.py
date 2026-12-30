"""Rebuild trips.csv (sample data, same every time)."""
import csv
import random
from pathlib import Path

# bus type -> km per litre
BUSES = {"coaster": 6.5, "standard": 4.0, "sleeper": 3.2}
DISTANCES = [165, 180, 340, 380, 470, 690, 880, 1210]

if __name__ == "__main__":
    rng = random.Random(4)
    with (Path(__file__).parent / "trips.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["trip_id", "bus_type", "distance_km", "km_per_litre"])
        for number in range(1, 251):
            bus = rng.choice(list(BUSES))
            writer.writerow([f"T{number:03d}", bus, rng.choice(DISTANCES), BUSES[bus]])

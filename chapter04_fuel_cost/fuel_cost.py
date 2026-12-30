"""Monthly fuel bill for a bus fleet, calculated by several MPI processes.

Run:  mpiexec -n 4 python fuel_cost.py --price 280
"""
import argparse
import csv
from pathlib import Path

from mpi4py import MPI

TRIPS_FILE = Path(__file__).parent / "trips.csv"


def load_trips(path=TRIPS_FILE):
    with path.open(newline="", encoding="utf-8") as file:
        return [
            {
                "id": row["trip_id"],
                "distance": float(row["distance_km"]),
                "km_per_litre": float(row["km_per_litre"]),
            }
            for row in csv.DictReader(file)
        ]


def split(items, parts):
    """Split a list into `parts` lists whose sizes differ by at most one."""
    return [items[i::parts] for i in range(parts)]


def fuel_litres(trips):
    return sum(trip["distance"] / trip["km_per_litre"] for trip in trips)


def main():
    comm = MPI.COMM_WORLD
    rank = comm.Get_rank()
    size = comm.Get_size()

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--price", type=float, default=280.0, help="rupees per litre")
    args = parser.parse_args()

    # Only rank 0 reads the file. scatter() needs exactly one item per
    # process, so the trips are first grouped into `size` lists.
    trips = load_trips() if rank == 0 else None
    chunks = split(trips, size) if rank == 0 else None
    my_trips = comm.scatter(chunks, root=0)

    my_litres = fuel_litres(my_trips)

    total_litres = comm.reduce(my_litres, op=MPI.SUM, root=0)
    summary = comm.gather((rank, len(my_trips), my_litres), root=0)

    if rank == 0:
        print(f"{'Process':<10}{'Trips':>7}{'Litres':>14}")
        for number, count, litres in summary:
            print(f"{number:<10}{count:>7}{litres:>14,.1f}")
        print("-" * 31)
        print(f"{'Total':<10}{len(trips):>7}{total_litres:>14,.1f}")
        print(f"Fuel bill at Rs {args.price:g} per litre: Rs {total_litres * args.price:,.0f}")

        if abs(total_litres - fuel_litres(trips)) > 1e-6:
            raise SystemExit("MPI total does not match the serial total")
        print("Check: same total as one process working alone")


if __name__ == "__main__":
    main()

"""Yearly sales report for a bus company, built with a process pool.

Every route has its own CSV file. One worker process reads one file, so
several files are processed at the same time.
"""
import argparse
import csv
import multiprocessing
import time
from collections import Counter
from pathlib import Path

from make_data import make_data


def summarise_route(path):
    """Runs inside a worker process: turn one CSV file into a few totals."""
    seats = revenue = cancelled = 0
    by_month = Counter()
    with Path(path).open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            if row["status"] == "cancelled":
                cancelled += 1
                continue
            sold = int(row["seats"])
            amount = sold * int(row["price"])
            seats += sold
            revenue += amount
            by_month[row["month"]] += amount
    return {
        "route": Path(path).stem,
        "seats": seats,
        "revenue": revenue,
        "cancelled": cancelled,
        "by_month": by_month,
    }


def run_serial(paths):
    return [summarise_route(path) for path in paths]


def run_parallel(paths, workers):
    with multiprocessing.Pool(processes=workers) as pool:
        # chunksize=1: a free worker takes the next file straight away
        return pool.map(summarise_route, paths, chunksize=1)


def print_report(results):
    print(f"{'Route':<22}{'Seats':>10}{'Cancelled':>12}{'Revenue (Rs)':>18}")
    for item in sorted(results, key=lambda r: r["revenue"], reverse=True):
        print(f"{item['route']:<22}{item['seats']:>10,}"
              f"{item['cancelled']:>12,}{item['revenue']:>18,}")

    months = Counter()
    for item in results:
        months.update(item["by_month"])
    print("-" * 62)
    print(f"{'Total':<22}{sum(r['seats'] for r in results):>10,}"
          f"{sum(r['cancelled'] for r in results):>12,}"
          f"{sum(r['revenue'] for r in results):>18,}")
    if months:
        month, amount = months.most_common(1)[0]
        print(f"Best month: {month} (Rs {amount:,})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=int, default=200_000, help="bookings per route")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    if args.rows < 1 or args.workers < 1:
        parser.error("--rows and --workers must be 1 or more")

    print(f"Creating sample data ({args.rows:,} bookings per route)...")
    paths = make_data(args.rows)

    start = time.perf_counter()
    serial = run_serial(paths)
    serial_time = time.perf_counter() - start

    start = time.perf_counter()
    parallel = run_parallel(paths, args.workers)
    parallel_time = time.perf_counter() - start

    if serial != parallel:
        raise SystemExit("Serial and parallel results do not match")

    print_report(parallel)
    print(f"\nOne process : {serial_time:.2f} s")
    print(f"{args.workers} processes : {parallel_time:.2f} s")
    print(f"Speedup     : {serial_time / parallel_time:.2f}x")


# Needed on Windows, where every worker imports this file again.
if __name__ == "__main__":
    main()

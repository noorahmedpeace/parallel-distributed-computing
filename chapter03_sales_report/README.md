# Chapter 3: Sales report with a process pool

A bus company has one ticket-sales file per route. This app reads all eight
files and prints a yearly report.

## What changed from the book

| Book: `process_pool.py` | This app |
|---|---|
| Squares the numbers 0 to 99 | Reads 8 CSV files with 200,000 bookings each |
| Prints a list | Prints seats, cancellations, revenue and best month |
| No timing | Compares one process with a pool |

## How it works

1. `make_data.py` creates the sample CSV files.
2. `pool.map()` gives each worker process one file.
3. Each worker returns only its totals, so little data moves between processes.
4. The main process joins the totals and prints the report.

Processes are used instead of threads because this is CPU work. In standard
Python, the GIL lets only one thread run Python code at a time.

## Run

```powershell
cd chapter03_sales_report
python sales_report.py
python sales_report.py --rows 50000 --workers 2
```

## Output

On a laptop with 4 logical processors:

```text
Route                      Seats   Cancelled      Revenue (Rs)
karachi-lahore           459,781      15,909     2,666,729,800
karachi-multan           460,070      16,139     1,932,294,000
...
Total                  3,679,758     127,956    10,119,417,000
Best month: 2026-12 (Rs 848,093,800)

One process : 5.77 s
4 processes : 3.28 s
Speedup     : 1.76x
```

The speedup is below 4x because starting the processes takes time, and the
workers share the same processor and disk. With very few rows, the pool can be
slower than one process.

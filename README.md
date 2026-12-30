# Parallel and Distributed Computing

Four small apps for one imaginary bus company. Each one takes an example from
*Python Parallel Programming Cookbook, Second Edition* (Giancarlo Zaccone, Packt)
and turns it into something a bus company could use, with new data and new code.

| Chapter | App | Topic | Book example |
|---|---|---|---|
| 3 | [Sales report](chapter03_sales_report) | Process pool | `process_pool.py` |
| 4 | [Fuel cost](chapter04_fuel_cost) | MPI scatter, gather, reduce | `scatter.py`, `gather.py`, `reduction.py` |
| 6 | [Seat booking](chapter06_seat_booking) | Sockets, client and server | `server.py`, `client.py` |
| 7 | [Timetable website](chapter07_timetable_web) | Flask in a Docker container | `dockerize.py`, `Dockerfile` |

The original examples are in the
[Packt repository](https://github.com/PacktPublishing/Python-Parallel-Programming-Cookbook-Second-Edition).

## Setup (Windows PowerShell)

```powershell
git clone https://github.com/noorahmedpeace/parallel-distributed-computing.git
cd parallel-distributed-computing
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Each folder has its own README with the commands to run that app.

## Tests

```powershell
python tests/test_all.py
```

The tests cover chapters 3, 6 and 7. The chapter 4 program checks its own
total against a serial calculation each time it runs.

All data is made up: routes, fares, trips and customers.

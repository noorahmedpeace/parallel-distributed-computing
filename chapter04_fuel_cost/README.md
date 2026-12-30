# Chapter 4: Fuel cost with MPI

Calculates the monthly fuel bill for 250 bus trips. The trips are shared
between several MPI processes.

## What changed from the book

| Book | This app |
|---|---|
| `scatter.py` sends the numbers 1 to 10 | Sends real records: distance and km per litre |
| Needs exactly 10 processes for 10 items | Works with any number of processes |
| `reduction.py` adds simple arrays | Adds the litres used by the whole fleet |

## How it works

1. Process 0 reads `trips.csv` and splits it into one list per process.
2. `scatter` sends each process its own list.
3. Every process calculates the litres for its trips.
4. `reduce` with `MPI.SUM` adds the litres together on process 0.
5. `gather` collects each process's share for the table.

`scatter` needs exactly one item per process. That is why the trips are first
grouped into lists.

## Run

After the setup in the main README, on Windows:

```powershell
$env:PATH = "$PWD\.venv\Library\bin;$env:PATH"
cd chapter04_fuel_cost
mpiexec -n 4 python fuel_cost.py --price 280
```

On Linux, install MPI first (`sudo apt install mpich`), then use the same
`mpiexec` command.

## Output

```text
Process     Trips        Litres
0              63       8,862.7
1              63       7,371.9
2              62       7,774.8
3              62       8,730.2
-------------------------------
Total         250      32,739.5
Fuel bill at Rs 280 per litre: Rs 9,167,072
Check: same total as one process working alone
```

With only 250 trips, MPI is not faster than one process. The example shows how
the work is divided and joined again.

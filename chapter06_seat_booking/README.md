# Chapter 6: Seat booking over sockets

A server keeps the seats of one bus. Clients connect to it to see free seats,
book a seat or cancel.

## What changed from the book

| Book: `server.py`, `client.py` | This app |
|---|---|
| Server sends the current time | Server answers list, book and cancel requests |
| One client at a time | One thread per client |
| No shared data | Seats are shared and protected by a lock |

## How it works

- Each request and reply is one line of JSON sent over TCP.
- `ThreadingTCPServer` starts a thread for every client.
- A `Lock` covers both checking a seat and saving the booking. Without it, two
  customers could get the same seat.

## Run

Terminal 1:

```powershell
cd chapter06_seat_booking
python server.py
```

Terminal 2:

```powershell
cd chapter06_seat_booking
python client.py list
python client.py book 5 Ayesha
python client.py book 5 Bilal
python client.py cancel 5 Ayesha
python rush_demo.py
```

## Output

```text
> python client.py book 5 Ayesha
Seat 5 booked for Ayesha
> python client.py book 5 Bilal
Seat 5 is already booked

> python rush_demo.py
30 customers asked for seat 7
Booked: 1, refused: 29
Seat 7 booked for Customer 2
```

The winner can change on each run, but there is always only one.

Bookings are kept in memory, so they are lost when the server stops. There is
no login, so the server listens only on this computer by default.

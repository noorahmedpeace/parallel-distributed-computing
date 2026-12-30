# Chapter 7: Timetable website in Docker

A bus timetable with a search page and a JSON API, packed into a Docker image
that can run on any cloud service that accepts containers.

## What changed from the book

| Book: `dockerize.py` | This app |
|---|---|
| Returns "Hello World!" | Search page and JSON API |
| Flask debug server | Gunicorn, made for real traffic |
| Runs as root | Runs as a normal user |
| Python 3.7 image | Python 3.13 slim image |

## Pages

| Address | Result |
|---|---|
| `/` | Timetable page with search |
| `/api/trips?from=karachi&to=lahore` | Matching trips as JSON |
| `/api/trips/3` | One trip, or a 404 error |
| `/health` | Shows that the app is running |

## Run with Docker

```powershell
cd chapter07_timetable_web
docker build -t bus-timetable .
docker run --rm -p 5000:5000 bus-timetable
```

Open <http://localhost:5000>.

## Run without Docker

```powershell
cd chapter07_timetable_web
python app.py
```

## Example

```text
> curl "http://localhost:5000/api/trips?from=karachi&to=sukkur"
[{"departs":"09:15","fare":2400,"from":"Karachi","id":3,"to":"Sukkur"}]
```

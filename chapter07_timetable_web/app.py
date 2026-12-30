"""Bus timetable: a web page and a small JSON API."""
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

TRIPS = [
    {"id": 1, "from": "Karachi", "to": "Hyderabad", "departs": "07:00", "fare": 900},
    {"id": 2, "from": "Karachi", "to": "Hyderabad", "departs": "15:30", "fare": 900},
    {"id": 3, "from": "Karachi", "to": "Sukkur", "departs": "09:15", "fare": 2400},
    {"id": 4, "from": "Karachi", "to": "Lahore", "departs": "18:00", "fare": 5800},
    {"id": 5, "from": "Lahore", "to": "Islamabad", "departs": "08:00", "fare": 2100},
    {"id": 6, "from": "Lahore", "to": "Multan", "departs": "11:45", "fare": 1900},
    {"id": 7, "from": "Islamabad", "to": "Peshawar", "departs": "13:00", "fare": 1100},
    {"id": 8, "from": "Quetta", "to": "Karachi", "departs": "20:30", "fare": 3600},
]


def find_trips(start="", end=""):
    start, end = start.strip().lower(), end.strip().lower()
    return [
        trip for trip in TRIPS
        if (not start or trip["from"].lower() == start)
        and (not end or trip["to"].lower() == end)
    ]


@app.route("/")
def home():
    start, end = request.args.get("from", ""), request.args.get("to", "")
    return render_template(
        "index.html",
        trips=find_trips(start, end),
        start=start,
        end=end,
        from_cities=sorted({trip["from"] for trip in TRIPS}),
        to_cities=sorted({trip["to"] for trip in TRIPS}),
    )


@app.route("/api/trips")
def api_trips():
    return jsonify(find_trips(request.args.get("from", ""), request.args.get("to", "")))


@app.route("/api/trips/<int:trip_id>")
def api_trip(trip_id):
    for trip in TRIPS:
        if trip["id"] == trip_id:
            return jsonify(trip)
    return jsonify(error="Trip not found"), 404


@app.route("/health")
def health():
    return jsonify(status="ok")


if __name__ == "__main__":
    app.run(port=5000)

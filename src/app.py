from flask import Flask, request, jsonify
from datetime import date
from chess_results import ChessResults

app = Flask(__name__)


def search(city: str, limit: int = 50):

    today = date.today()

    client = ChessResults(cache=True)

    # Search WITHOUT ends_from
    results = client.search(
        location=city,
        limit=2000
    )

    tournaments_json = {}

    # Filter locally by tournament END date
    upcoming = [
        t for t in results
        if t.end_date is not None and t.end_date >= today
    ]

    # Limit final results
    upcoming = upcoming[:limit]

    for t in upcoming:

        try:
            event = client.tournament(t.id)

            event_city = (
                getattr(event, "location", None)
                or getattr(event, "city", None)
                or t.location
                or city
            )

        except Exception:
            event_city = t.location or city

        tournaments_json[str(t.id)] = {
            "name": t.name,
            "city": event_city,
            "date_starts": str(t.start_date) if t.start_date else None,
            "date_ends": str(t.end_date) if t.end_date else None,
            "id": t.id
        }

    return tournaments_json


@app.route("/")
def home():

    return """
    <h2>Chess Tournament Search API</h2>
    <title>Chess Tournament Search API</title>

    <h3>Search cities</h3>

    <a href="/city_search?city=Athens">Athens</a><br>
    <a href="/city_search?city=Thessaloniki">Thessaloniki</a><br>

    <h3>Debug</h3>
    <a href="/debug">Debug endpoint</a>
    """


@app.route("/city_search")
def index():

    city = request.args.get("city")

    if not city:
        return jsonify({
            "error": "Missing city parameter"
        }), 400

    try:

        limit = int(request.args.get("limit", 50))
        limit = max(1, min(limit, 2000))

        results = search(city, limit)

        return jsonify({
            "city": city,
            "date_from": date.today().isoformat(),
            "total": len(results),
            "tournaments": results
        })

    except Exception as e:

        app.logger.exception("Tournament search failed")

        return jsonify({
            "error": str(e),
            "type": type(e).__name__
        }), 500


@app.route("/debug")
def debug():

    client = ChessResults(cache=True)

    today = date.today()

    tests = {}

    for city in ["Athens", "Thessaloniki"]:

        try:

            results = client.search(
                location=city,
                limit=2000
            )

            upcoming = [
                t for t in results
                if t.end_date is not None
                and t.end_date >= today
            ]

            tests[city] = {
                "today": today.isoformat(),
                "raw_results": len(results),
                "upcoming_results": len(upcoming),
                "sample": [
                    {
                        "id": t.id,
                        "name": t.name,
                        "location": t.location,
                        "start": str(t.start_date),
                        "end": str(t.end_date)
                    }
                    for t in upcoming[:10]
                ]
            }

        except Exception as e:

            tests[city] = {
                "error": str(e)
            }

    return jsonify(tests)

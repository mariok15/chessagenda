
from flask import Flask, request, jsonify
from datetime import date
from chess_results import ChessResults
import inspect
import chess_results

app = Flask(__name__)


def search(city: str, ends_from: str = None, limit: int = 50):

    if ends_from is None:
        ends_from = date.today().isoformat()

    client = ChessResults(cache=True)

    results = client.search(
        location=city,
        ends_from=ends_from,
        limit=limit
    )

    tournaments_json = {}

    for t in results:
        try:
            event = client.tournament(t.id)

            event_city = (
                getattr(event, "location", None)
                or getattr(event, "city", None)
                or city
            )

        except Exception:
            event_city = city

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
    <p>
        <a href="/city_search?city=Athens">Athens</a><br>
        <a href="/city_search?city=Thessaloniki">Thessaloniki</a><br>
        <a href="/debug">Debug</a>
    </p>
    """


@app.route("/city_search")
def index():

    city = request.args.get("city")

    if not city:
        return jsonify({
            "error": "Missing city parameter"
        }), 400

    try:
        results = search(city)

        return jsonify({
            "city": city,
            "ends_from": date.today().isoformat(),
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

    tests = {}

    for city in ["Athens", "Thessaloniki", "Athina", "Saloniki"]:

        tests[city] = {}

        for use_date in [False, True]:

            try:
                params = {
                    "location": city,
                    "limit": 10
                }

                if use_date:
                    params["ends_from"] = date.today().isoformat()

                results = client.search(**params)

                tests[city]["with_date" if use_date else "without_date"] = [
                    {
                        "id": t.id,
                        "name": t.name,
                        "location": t.location,
                        "start": str(t.start_date),
                        "end": str(t.end_date)
                    }
                    for t in results
                ]

            except Exception as e:
                tests[city]["error"] = str(e)

    return jsonify(tests)

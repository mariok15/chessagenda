
from flask import Flask, request, jsonify
import json
from chess_results import ChessResults

app = Flask(__name__)


def search(city: str, ends_from: str = "2026-01-01", limit: int = 50) -> str:
    client = ChessResults(cache=True)

    results = client.search(
        location=city,
        ends_from=ends_from,
        limit=limit,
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
            "id": t.id,
        }

    return tournaments_json


@app.route("/")
def home():
    return """
    <h2>Chess Tournament Search API</h2>
    <p>Use: /city_search?city=Thessaloniki</p>
    """


@app.route("/city_search")
def index():
    city = request.args.get("city")

    if not city:
        return jsonify({
            "error": "Missing city parameter",
            "example": "/city_search?city=Thessaloniki"
        }), 400

    try:
        results = search(city)
        return jsonify(results)

    except Exception as e:
        app.logger.exception("Tournament search failed")

        return jsonify({
            "error": str(e),
            "type": type(e).__name__
        }), 500

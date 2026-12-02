from flask import Flask
import json
from chess_results import ChessResults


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
            event_city = getattr(event, "location", None) or getattr(event, "city", city)
        except Exception:
            event_city = city

        tournaments_json[str(t.id)] = {
            "name": t.name,
            "city": event_city,
            "date_starts": str(t.start_date) if t.start_date else None,
            "date_ends": str(t.end_date) if t.end_date else None,
            "id": t.id,
        }

    return json.dumps(tournaments_json, indent=2, ensure_ascii=False)

app = Flask(__name__)

@app.route("/city_search")
def index():
    try:
        return search(request.args["city"])
    except Exception as e:
        return jsonify({"error": e})

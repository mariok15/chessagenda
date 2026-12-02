from flask import Flask, request, jsonify
from datetime import date
from chess_results import ChessResults

app = Flask(__name__)


def search(city: str, ends_from: str = None, limit: int = 50):

    # Automatically use today's date
    if ends_from is None:
        ends_from = date.today().isoformat()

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
    <p>Example:</p>
    <a href="/city_search?city=Thessaloniki">
        Search Thessaloniki tournaments
    </a>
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

        return jsonify({
            "city": city,
            "ends_from": date.today().isoformat(),
            "total": len(results),
            "tournaments": results
        })

    except Exception as e:

        app.logger.exception("Tournament search failed")

@app.route("/debug")
def debug():
    import inspect
    import chess_results

    client = ChessResults(cache=True)

    try:
        signature = str(inspect.signature(client.search))
    except Exception as e:
        signature = str(e)

    try:
        results = client.search("Athens")
        sample = str(list(results)[:5])
    except Exception as e:
        sample = f"{type(e).__name__}: {e}"

    return jsonify({
        "package_location": chess_results.__file__,
        "search_signature": signature,
        "search_test": sample
    })


        return jsonify({
            "error": str(e),
            "type": type(e).__name__
        }), 500

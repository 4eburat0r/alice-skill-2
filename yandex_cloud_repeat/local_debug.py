import os

from flask import Flask, jsonify, request

from main import handler


app = Flask(__name__)


@app.get("/")
def healthcheck():
    return {"status": "ok", "message": "Use POST /post"}


@app.post("/post")
def post_handler():
    event = request.get_json(force=True)
    return jsonify(handler(event, {}))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    app.run(host="0.0.0.0", port=port, debug=False)

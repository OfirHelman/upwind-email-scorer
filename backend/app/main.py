import logging
import os

from dotenv import load_dotenv

load_dotenv()

from flask import Flask, jsonify, request

from app.llm.analyzer import analyze as llm_analyze
from app.rules.engine import run_rules
from app.schemas.request import AnalyzeRequest
from app.schemas.response import AnalyzeResponse
from app.scoring import compute_score_and_verdict

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 256 * 1024

logger = logging.getLogger(__name__)


@app.errorhandler(Exception)
def handle_unexpected_error(error):
    logger.exception("Unhandled exception")
    return jsonify({"error": "Internal server error"}), 500


@app.errorhandler(413)
def handle_payload_too_large(error):
    return jsonify({"error": "Request body too large"}), 413


def _require_auth() -> tuple | None:
    """Verify the X-Addon-Token header. Returns (response, status) if invalid, None if valid."""
    expected = os.getenv("ADDON_AUTH_TOKEN")
    if not expected:
        return jsonify({"error": "Server misconfigured"}), 500
    provided = request.headers.get("X-Addon-Token")
    if not provided or provided != expected:
        return jsonify({"error": "Unauthorized"}), 401
    return None


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


@app.route("/api/v1/analyze", methods=["POST"])
def analyze():
    auth_error = _require_auth()
    if auth_error is not None:
        return auth_error

    data = request.get_json(silent=True)
    print("-------------- Body request: --------------\n", data)
    if data is None:
        return jsonify({"error": "Request body must be valid JSON"}), 400

    try:
        parsed_request = AnalyzeRequest.from_dict(data)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    triggered_rules = run_rules(parsed_request)
    llm_score, llm_summary = llm_analyze(parsed_request)
    final_score, verdict = compute_score_and_verdict(triggered_rules, llm_score)

    response = AnalyzeResponse(
        score=final_score,
        verdict=verdict,
        triggered_rules=triggered_rules,
        llm_summary=llm_summary,
    )
    print("-------------- response: --------------\n",response)
    return jsonify(response.to_dict())


if __name__ == "__main__":
    app.run(port=8000)

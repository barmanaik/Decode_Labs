from __future__ import annotations
from flask import Blueprint, jsonify, render_template, request
from app.security.constants import MAX_LENGTH
from app.services.analysis_service import AnalysisService

bp = Blueprint("main", __name__)
_analysis_service = AnalysisService()


@bp.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@bp.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


@bp.route("/api/analyze", methods=["POST"])
def analyze():
    payload = request.get_json(silent=True) or {}
    password = payload.get("password", "")

    if not isinstance(password, str):
        return jsonify({"error": "`password` must be a string."}), 400

    if len(password) > MAX_LENGTH:
        return jsonify({"error": f"Password exceeds {MAX_LENGTH} characters."}), 400

    persist = bool(payload.get("save_report", False))
    report = _analysis_service.analyze(password, persist_report=persist)
    return jsonify(report), 200

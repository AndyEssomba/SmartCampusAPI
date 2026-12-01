"""Webhook du partenaire de stages : logique partagée (web + API) et routes de l'API."""
import requests
from flask import Blueprint, jsonify, request

from .auth import login_required

bp = Blueprint("webhooks", __name__)


# --- Logique partagée ---------------------------------------------------------------

def ping_partner(url):
    """Vérifie qu'une URL de webhook partenaire répond. Renvoie (code HTTP, début du corps)."""
    r = requests.get(url, timeout=5)
    return r.status_code, r.text[:500]


# --- API ----------------------------------------------------------------------------

@bp.post("/api/webhooks/test")
@login_required
def api_test_webhook():
    status, body = ping_partner(request.get_json(force=True).get("url", ""))
    return jsonify(status=status, body=body)


@bp.get("/internal/status")
def internal_status():
    """Simule un service interne (type métadonnées cloud), joignable seulement depuis le serveur."""
    if request.remote_addr not in ("127.0.0.1", "::1"):
        return jsonify(error="service interne"), 403
    return jsonify(service="campus-internal", db_password="FAKE-db-password",
                   cloud_key="FAKE-AKIA-CAMPUS")

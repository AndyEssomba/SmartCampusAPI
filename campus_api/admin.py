"""Administration : logique partagée (web + API) et routes de l'API."""
import os
import subprocess

from flask import Blueprint, current_app, g, jsonify, request

from . import db
from .auth import login_required

bp = Blueprint("admin", __name__, url_prefix="/api/admin")


# --- Logique partagée ---------------------------------------------------------------

def list_accounts():
    return db.query("SELECT id, email, role, first_name, last_name FROM users ORDER BY id")


def build_archive(course):
    """Archive les justificatifs pour le jury d'un cours. Renvoie le nom de l'archive."""
    out_dir = current_app.config["REPORT_DIR"]
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(current_app.config["UPLOAD_DIR"], exist_ok=True)
    cmd = f"tar -czf {out_dir}/rapport-{course}.tar.gz -C {current_app.config['UPLOAD_DIR']} ."
    subprocess.run(cmd, shell=True, check=False)
    return f"rapport-{course}.tar.gz"


# --- API ----------------------------------------------------------------------------

def _is_admin():
    return g.user.get("role") == "admin"


@bp.get("/export")
@login_required
def api_export():
    if not _is_admin():
        return jsonify(error="réservé aux administrateurs"), 403
    return jsonify(users=list_accounts())


@bp.post("/reports")
@login_required
def api_build_report():
    if not _is_admin():
        return jsonify(error="réservé aux administrateurs"), 403
    name = build_archive(request.get_json(force=True).get("course", ""))
    return jsonify(status="généré", archive=name), 201

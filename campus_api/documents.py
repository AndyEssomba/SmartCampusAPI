"""Justificatifs d'absence : logique partagée (web + API) et routes de l'API."""
import os

from flask import Blueprint, current_app, g, jsonify, request, send_file

from . import db
from .auth import login_required

bp = Blueprint("documents", __name__, url_prefix="/api/documents")


# --- Logique partagée ---------------------------------------------------------------

def save_document(owner_id, f, kind="justificatif"):
    folder = os.path.join(current_app.config["UPLOAD_DIR"], str(owner_id))
    os.makedirs(folder, exist_ok=True)
    f.save(os.path.join(folder, f.filename))
    db.execute("INSERT INTO documents (owner_id, filename, stored_name, kind) VALUES (:o, :f, :s, :k)",
               o=owner_id, f=f.filename, s=f.filename, k=kind)
    return f.filename


def documents_of(owner_id):
    return db.query("SELECT id, owner_id, filename, kind FROM documents WHERE owner_id = :o ORDER BY id",
                    o=owner_id)


def document_path(owner_id, filename):
    """Chemin du fichier sur le disque, ou None s'il n'existe pas."""
    path = os.path.join(current_app.config["UPLOAD_DIR"], str(owner_id), filename)
    return path if os.path.isfile(path) else None


# --- API ----------------------------------------------------------------------------

@bp.post("")
@login_required
def api_upload():
    f = request.files.get("file")
    if f is None:
        return jsonify(error="fichier manquant"), 400
    name = save_document(g.user["id"], f, request.form.get("kind", "justificatif"))
    return jsonify(status="enregistré", owner_id=g.user["id"], filename=name), 201


@bp.get("")
@login_required
def api_list_mine():
    return jsonify(documents=documents_of(g.user["id"]))


@bp.get("/<int:owner_id>/<path:filename>")
@login_required
def api_download(owner_id, filename):
    path = document_path(owner_id, filename)
    if path is None:
        return jsonify(error="introuvable"), 404
    return send_file(path)

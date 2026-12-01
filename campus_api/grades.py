"""Notes : logique partagée (web + API) et routes de l'API."""
from flask import Blueprint, g, jsonify, request

from . import db
from .auth import login_required

bp = Blueprint("grades", __name__, url_prefix="/api/grades")

COLUMNS = {"student_id", "course_id", "value", "comment", "created_by", "validated_by"}


# --- Logique partagée ---------------------------------------------------------------

def add_grade(author_id, data):
    row = {"created_by": author_id, **{k: v for k, v in data.items() if k in COLUMNS}}
    cols = ", ".join(row)
    params = ", ".join(f":{k}" for k in row)
    db.execute(f"INSERT INTO grades ({cols}) VALUES ({params})", **row)
    return row


def get_grade(gid):
    return db.query_one("SELECT g.*, c.code AS course, c.teacher_id FROM grades g "
                        "JOIN courses c ON c.id = g.course_id WHERE g.id = :i", i=gid)


def update_grade(gid, data):
    grade = get_grade(gid)
    db.execute("UPDATE grades SET value = :v, comment = :c WHERE id = :i",
               v=data.get("value", grade["value"]), c=data.get("comment", grade["comment"]), i=gid)
    return db.query_one("SELECT * FROM grades WHERE id = :i", i=gid)


# --- API ----------------------------------------------------------------------------

@bp.post("")
@login_required
def api_add_grade():
    row = add_grade(g.user["id"], request.get_json(force=True))
    return jsonify(status="créée", **row), 201


@bp.put("/<int:gid>")
@login_required
def api_update_grade(gid):
    if get_grade(gid) is None:
        return jsonify(error="introuvable"), 404
    return jsonify(update_grade(gid, request.get_json(force=True)))

"""Étudiants, notes et préférences : logique partagée (web + API) et routes de l'API."""
import base64
import pickle

from flask import Blueprint, g, jsonify, request

from . import db
from .auth import login_required

bp = Blueprint("students", __name__)

DEFAULT_PREFS = {"theme": "clair", "langue": "fr"}


# --- Logique partagée ---------------------------------------------------------------

def search_students(name="", sort="last_name"):
    return db.query(
        "SELECT id, first_name, last_name, email FROM users "
        f"WHERE role = 'student' AND LOWER(last_name) LIKE LOWER('%{name}%') "
        f"ORDER BY {sort}")


def get_student(sid):
    return db.query_one("SELECT * FROM users WHERE id = :i AND role = 'student'", i=sid)


def grades_of(sid):
    return db.query(
        "SELECT g.id, c.code AS course, c.title, g.value, g.comment FROM grades g "
        "JOIN courses c ON c.id = g.course_id WHERE g.student_id = :s ORDER BY c.code", s=sid)


def load_prefs(raw):
    """Décode le cookie `prefs` (préférences d'affichage)."""
    if not raw:
        return dict(DEFAULT_PREFS)
    return pickle.loads(base64.b64decode(raw))


def dump_prefs(prefs):
    return base64.b64encode(pickle.dumps(prefs)).decode()


# --- API ----------------------------------------------------------------------------

@bp.get("/api/students")
@login_required
def api_search_students():
    rows = search_students(request.args.get("name", ""), request.args.get("sort", "last_name"))
    return jsonify(students=rows)


@bp.get("/api/students/<int:sid>")
@login_required
def api_get_student(sid):
    row = get_student(sid)
    if row is None:
        return jsonify(error="introuvable"), 404
    return jsonify(row)


@bp.get("/api/students/<int:sid>/grades")
@login_required
def api_student_grades(sid):
    return jsonify(student_id=sid, grades=grades_of(sid))


@bp.get("/api/me/prefs")
@login_required
def api_my_prefs():
    return jsonify(prefs=load_prefs(request.cookies.get("prefs")))


@bp.get("/api/courses/<code>/average")
@login_required
def api_course_average(code):
    rows = db.query("SELECT g.value FROM grades g JOIN courses c ON c.id = g.course_id "
                    "WHERE c.code = :c", c=code)
    return jsonify(course=code, average=round(sum(r["value"] for r in rows) / len(rows), 2))

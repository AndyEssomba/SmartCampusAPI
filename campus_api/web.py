"""Interface web de CampusAPI (pages HTML rendues côté serveur avec Jinja)."""
import functools

from flask import (Blueprint, abort, flash, g, make_response, redirect, render_template, request,
                   send_file, session, url_for)
from markupsafe import Markup

from . import admin, auth, db, documents, grades, students, webhooks

bp = Blueprint("web", __name__)

ROLE_LABELS = {"student": "Étudiant", "teacher": "Enseignant", "admin": "Administration"}


# --- Session et droits -------------------------------------------------------------

@bp.before_app_request
def load_context():
    prefs = students.load_prefs(request.cookies.get("prefs"))
    g.prefs = prefs if isinstance(prefs, dict) else dict(students.DEFAULT_PREFS)
    g.user = None
    if "uid" in session:
        g.user = {"id": session["uid"], "role": session.get("role"), "name": session.get("name")}


@bp.app_context_processor
def inject():
    return {"current_user": g.get("user"), "prefs": g.get("prefs", students.DEFAULT_PREFS),
            "role_labels": ROLE_LABELS}


def login_required(view):
    @functools.wraps(view)
    def wrapper(*args, **kwargs):
        if g.user is None:
            flash("Connectez-vous pour accéder à cette page.", "info")
            return redirect(url_for("web.login", next=request.path))
        return view(*args, **kwargs)
    return wrapper


def role_required(*roles):
    def deco(view):
        @functools.wraps(view)
        @login_required
        def wrapper(*args, **kwargs):
            if g.user["role"] not in roles:
                abort(403)
            return view(*args, **kwargs)
        return wrapper
    return deco


# --- Pages publiques ---------------------------------------------------------------

@bp.get("/")
def home():
    if g.user:
        return redirect(url_for("web.dashboard"))
    return render_template("accueil.html")


@bp.get("/cours")
def courses():
    q = request.args.get("q", "")
    rows = db.query("SELECT c.code, c.title, c.description, u.first_name, u.last_name "
                    "FROM courses c JOIN users u ON u.id = c.teacher_id "
                    "WHERE LOWER(c.title) LIKE LOWER(:q) OR LOWER(c.code) LIKE LOWER(:q) ORDER BY c.code",
                    q=f"%{q}%")
    message = None
    if q and not rows:
        message = Markup(f"Aucun cours ne correspond à <strong>{q}</strong>.")
    return render_template("cours.html", courses=rows, q=q, message=message)


@bp.route("/connexion", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user, err = auth.check_credentials(request.form.get("email", ""), request.form.get("password", ""))
        if err:
            flash(err[0].capitalize() + ".", "error")
            return render_template("connexion.html", email=request.form.get("email", "")), err[1]
        session.clear()
        session["uid"] = user["id"]
        session["role"] = user["role"]
        session["name"] = f"{user['first_name']} {user['last_name']}"
        return redirect(request.args.get("next") or url_for("web.dashboard"))
    return render_template("connexion.html")


@bp.get("/deconnexion")
def logout():
    session.clear()
    flash("Vous êtes déconnecté.", "info")
    return redirect(url_for("web.home"))


@bp.route("/inscription", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        created, err = auth.register_user(request.form.to_dict())
        if err:
            flash(err[0].capitalize() + ".", "error")
            return render_template("inscription.html"), err[1]
        flash("Compte créé. Vous pouvez vous connecter.", "success")
        return redirect(url_for("web.login"))
    return render_template("inscription.html")


@bp.route("/preferences", methods=["GET", "POST"])
def preferences():
    if request.method == "POST":
        prefs = {"theme": request.form.get("theme", "clair"), "langue": request.form.get("langue", "fr")}
        resp = make_response(redirect(url_for("web.preferences")))
        resp.set_cookie("prefs", students.dump_prefs(prefs), max_age=365 * 24 * 3600)
        flash("Préférences enregistrées.", "success")
        return resp
    return render_template("preferences.html")


# --- Tableau de bord ---------------------------------------------------------------

@bp.get("/tableau-de-bord")
@login_required
def dashboard():
    role = g.user["role"]
    if role == "student":
        return render_template("etudiant/tableau.html", grades=students.grades_of(g.user["id"]),
                               docs=documents.documents_of(g.user["id"]))
    if role == "teacher":
        return render_template("enseignant/tableau.html", courses=_courses_of(g.user["id"]))
    return redirect(url_for("web.admin_home"))


# --- Étudiant ----------------------------------------------------------------------

@bp.get("/bulletin/<int:sid>")
def bulletin(sid):
    student = students.get_student(sid)
    if student is None:
        abort(404)
    rows = students.grades_of(sid)
    avg = round(sum(r["value"] for r in rows) / len(rows), 2) if rows else None
    return render_template("bulletin.html", student=student, grades=rows, average=avg)


@bp.route("/justificatifs", methods=["GET", "POST"])
@login_required
def my_documents():
    if request.method == "POST":
        f = request.files.get("file")
        if f is None or not f.filename:
            flash("Choisissez un fichier.", "error")
        else:
            name = documents.save_document(g.user["id"], f, request.form.get("kind", "justificatif"))
            flash(f"Justificatif « {name} » déposé.", "success")
        return redirect(url_for("web.my_documents"))
    return render_template("etudiant/justificatifs.html", docs=documents.documents_of(g.user["id"]))


@bp.get("/justificatifs/<int:owner_id>/<path:filename>")
@login_required
def download_document(owner_id, filename):
    path = documents.document_path(owner_id, filename)
    if path is None:
        abort(404)
    return send_file(path)


# --- Enseignant --------------------------------------------------------------------

def _courses_of(teacher_id):
    return db.query("SELECT c.id, c.code, c.title, "
                    "(SELECT COUNT(*) FROM enrollments e WHERE e.course_id = c.id) AS nb "
                    "FROM courses c WHERE c.teacher_id = :t ORDER BY c.code", t=teacher_id)


@bp.get("/enseignant/cours/<code>")
@role_required("teacher", "admin")
def course_detail(code):
    course = db.query_one("SELECT * FROM courses WHERE code = :c", c=code)
    if course is None:
        abort(404)
    rows = db.query(
        "SELECT u.id, u.first_name, u.last_name, g.id AS grade_id, g.value, g.comment "
        "FROM enrollments e JOIN users u ON u.id = e.student_id "
        "LEFT JOIN grades g ON g.student_id = u.id AND g.course_id = e.course_id "
        "WHERE e.course_id = :c ORDER BY u.last_name", c=course["id"])
    return render_template("enseignant/cours.html", course=course, rows=rows)


@bp.post("/enseignant/notes")
@login_required
def add_grade():
    data = request.form.to_dict()
    grades.add_grade(g.user["id"], data)
    flash("Note enregistrée.", "success")
    course = db.query_one("SELECT code FROM courses WHERE id = :i", i=data.get("course_id"))
    return redirect(url_for("web.course_detail", code=course["code"]) if course else url_for("web.dashboard"))


@bp.route("/enseignant/notes/<int:gid>", methods=["GET", "POST"])
@login_required
def edit_grade(gid):
    grade = grades.get_grade(gid)
    if grade is None:
        abort(404)
    if request.method == "POST":
        grades.update_grade(gid, request.form.to_dict())
        flash("Note modifiée.", "success")
        return redirect(url_for("web.course_detail", code=grade["course"]))
    student = db.query_one("SELECT first_name, last_name FROM users WHERE id = :i", i=grade["student_id"])
    return render_template("enseignant/note.html", grade=grade, student=student)


@bp.get("/enseignant/recherche")
@role_required("teacher", "admin")
def search():
    name = request.args.get("nom", "")
    sort = request.args.get("tri", "last_name")
    rows = students.search_students(name, sort) if "nom" in request.args else None
    return render_template("enseignant/recherche.html", rows=rows, name=name, sort=sort)


# --- Administration ----------------------------------------------------------------

@bp.get("/admin")
@role_required("admin")
def admin_home():
    return render_template("admin/tableau.html", accounts=admin.list_accounts(),
                           courses=db.query("SELECT code, title FROM courses ORDER BY code"))


@bp.post("/admin/archive")
@login_required
def admin_archive():
    name = admin.build_archive(request.form.get("course", ""))
    flash(f"Archive {name} générée.", "success")
    return redirect(url_for("web.admin_home"))


@bp.post("/admin/webhook")
@login_required
def admin_webhook():
    status, body = webhooks.ping_partner(request.form.get("url", ""))
    return render_template("admin/webhook.html", url=request.form.get("url", ""), status=status, body=body)

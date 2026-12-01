"""Accès à la base (SQLAlchemy Core). PostgreSQL en Docker, SQLite en local."""
import hashlib

import click
from flask import current_app
from sqlalchemy import create_engine, inspect, text

TABLES = ("documents", "grades", "enrollments", "courses", "users")


def init_app(app):
    engine = create_engine(app.config["DATABASE_URL"], future=True)
    app.extensions["db"] = engine
    with app.app_context():
        if not inspect(engine).has_table("users"):
            create_schema(engine)
            seed(engine)

    @app.cli.command("reset-db")
    def reset_db_command():
        """Supprime et recrée la base avec les données de démonstration."""
        with engine.begin() as c:
            for t in TABLES:
                c.execute(text(f"DROP TABLE IF EXISTS {t}"))  # nosec B608 : noms de tables fixes
        create_schema(engine)
        seed(engine)
        click.echo("Base réinitialisée.")


def engine():
    return current_app.extensions["db"]


def query(sql, **params):
    with engine().connect() as c:
        return [dict(r) for r in c.execute(text(sql), params).mappings().all()]


def query_one(sql, **params):
    rows = query(sql, **params)
    return rows[0] if rows else None


def execute(sql, **params):
    with engine().begin() as c:
        return c.execute(text(sql), params)


def _pk(eng):
    return "SERIAL PRIMARY KEY" if eng.dialect.name == "postgresql" else "INTEGER PRIMARY KEY AUTOINCREMENT"


def create_schema(eng):
    pk = _pk(eng)
    with eng.begin() as c:
        c.execute(text(f"""CREATE TABLE users (
            id {pk}, email TEXT UNIQUE NOT NULL, pwd_hash TEXT NOT NULL,
            role TEXT NOT NULL, first_name TEXT, last_name TEXT)"""))
        c.execute(text(f"""CREATE TABLE courses (
            id {pk}, code TEXT UNIQUE NOT NULL, title TEXT NOT NULL,
            teacher_id INTEGER NOT NULL, description TEXT)"""))
        c.execute(text("""CREATE TABLE enrollments (
            student_id INTEGER NOT NULL, course_id INTEGER NOT NULL)"""))
        c.execute(text(f"""CREATE TABLE grades (
            id {pk}, student_id INTEGER NOT NULL, course_id INTEGER NOT NULL,
            value REAL NOT NULL, comment TEXT, created_by INTEGER, validated_by INTEGER)"""))
        c.execute(text(f"""CREATE TABLE documents (
            id {pk}, owner_id INTEGER NOT NULL, filename TEXT NOT NULL,
            stored_name TEXT NOT NULL, kind TEXT)"""))


def legacy_hash(password):
    return hashlib.sha256(password.encode()).hexdigest()


# Données fictives. Les mots de passe sont listés dans le README (comptes de test).
USERS = [
    (1, "admin@campus.fr", "AdminCampus2026!", "admin", "Agnès", "Scolarité"),
    (2, "prof.martin@campus.fr", "Martin2026", "teacher", "Claire", "Martin"),
    (3, "prof.nguyen@campus.fr", "Nguyen2026", "teacher", "Minh", "Nguyen"),
    (4, "prof.dubois@campus.fr", "Dubois2026", "teacher", "Paul", "Dubois"),
    (42, "alice@etu.campus.fr", "alice2026", "student", "Alice", "Durand"),
    (43, "bob@etu.campus.fr", "bob2026", "student", "Bob", "Leroy"),
    (44, "chloe@etu.campus.fr", "chloe2026", "student", "Chloé", "Benali"),
    (45, "david@etu.campus.fr", "david2026", "student", "David", "Moreau"),
    (46, "emma@etu.campus.fr", "emma2026", "student", "Emma", "Petit"),
    (47, "farid@etu.campus.fr", "farid2026", "student", "Farid", "Haddad"),
    (48, "gaelle@etu.campus.fr", "gaelle2026", "student", "Gaëlle", "Roux"),
    (49, "hugo@etu.campus.fr", "hugo2026", "student", "Hugo", "Lambert"),
]
COURSES = [
    (1, "SEC101", "Sécurité applicative", 2, "Menaces, OWASP Top 10, codage sécurisé."),
    (2, "CLD201", "Cloud et conteneurs", 3, "Docker, Kubernetes, IAM dans le cloud."),
    (3, "DEV301", "Développement web", 2, "Flask, API REST, templates, tests."),
    (4, "RES202", "Réseaux et protocoles", 4, "TCP/IP, TLS, DNS, HTTP."),
]
ENROLLMENTS = {
    1: (42, 43, 44, 46, 49),
    2: (42, 43, 44, 45, 48),
    3: (42, 45, 46, 47),
    4: (43, 44, 48, 49),
}
GRADES = [
    (42, 1, 15.5, "Bon travail sur l'analyse de risque.", 2),
    (42, 2, 12.0, "Des progrès à faire sur IAM.", 3),
    (43, 1, 8.0, "Rendu incomplet.", 2),
    (43, 2, 17.0, "Excellent.", 3),
    (44, 1, 13.5, "Correct.", 2),
    (42, 3, 16.0, "API propre et bien testée.", 2),
    (45, 3, 11.0, "Templates à revoir.", 2),
    (46, 3, 14.5, "Bonne maîtrise de Flask.", 2),
    (45, 2, 10.5, "Manque de rigueur sur les images.", 3),
    (48, 2, 15.0, "Très bon TP Kubernetes.", 3),
    (43, 4, 12.5, "Correct sur TLS.", 4),
    (48, 4, 18.0, "Remarquable.", 4),
    (49, 4, 9.0, "Revoir le modèle OSI.", 4),
]


def seed(eng):
    with eng.begin() as c:
        for uid, email, pwd, role, fn, ln in USERS:
            c.execute(text("INSERT INTO users (id, email, pwd_hash, role, first_name, last_name) "
                           "VALUES (:i, :e, :h, :r, :f, :l)"),
                      dict(i=uid, e=email, h=legacy_hash(pwd), r=role, f=fn, l=ln))
        for cid, code, title, tid, desc in COURSES:
            c.execute(text("INSERT INTO courses (id, code, title, teacher_id, description) "
                           "VALUES (:i, :c, :t, :p, :d)"),
                      dict(i=cid, c=code, t=title, p=tid, d=desc))
        for cid, students in ENROLLMENTS.items():
            for sid in students:
                c.execute(text("INSERT INTO enrollments VALUES (:s, :c)"), dict(s=sid, c=cid))
        for sid, cid, val, com, by in GRADES:
            c.execute(text("INSERT INTO grades (student_id, course_id, value, comment, created_by) "
                           "VALUES (:s, :c, :v, :m, :b)"), dict(s=sid, c=cid, v=val, m=com, b=by))
        if eng.dialect.name == "postgresql":
            for t in ("users", "courses", "grades", "documents"):
                c.execute(text(f"SELECT setval(pg_get_serial_sequence('{t}', 'id'), "  # nosec B608 : noms de tables fixes
                               f"COALESCE((SELECT MAX(id) FROM {t}), 1))"))

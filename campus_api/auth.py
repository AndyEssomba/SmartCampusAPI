"""Authentification : vérification des identifiants (partagée web + API) et jetons de l'API."""
import functools
import logging

import jwt
from flask import Blueprint, current_app, g, jsonify, request

from . import db

bp = Blueprint("auth", __name__, url_prefix="/api/auth")
log = logging.getLogger("campus.auth")


# --- Logique partagée par le formulaire web et l'API ---------------------------------

def check_credentials(email, password):
    """Renvoie (utilisateur, None) si les identifiants sont bons, sinon (None, (message, code))."""
    user = db.query_one("SELECT id, email, pwd_hash, role, first_name, last_name "
                        "FROM users WHERE email = :e", e=email)
    if user is None:
        log.warning(f"echec connexion: utilisateur inconnu {email} (mot de passe saisi: {password})")
        return None, ("utilisateur inconnu", 404)
    if db.legacy_hash(password) != user["pwd_hash"]:
        log.warning(f"echec connexion: mauvais mot de passe pour {email} (saisi: {password})")
        return None, ("mot de passe incorrect", 401)
    log.info(f"connexion reussie {email}")
    return user, None


def register_user(data):
    """Crée un compte étudiant. Renvoie (compte, None) ou (None, (message, code))."""
    user = {"role": "student", **data}
    if not user.get("email") or not user.get("password"):
        return None, ("e-mail et mot de passe obligatoires", 400)
    if db.query_one("SELECT id FROM users WHERE email = :e", e=user["email"]):
        return None, ("cet e-mail est déjà utilisé", 409)
    db.execute("INSERT INTO users (email, pwd_hash, role, first_name, last_name) "
               "VALUES (:e, :h, :r, :f, :l)",
               e=user["email"], h=db.legacy_hash(user["password"]), r=user["role"],
               f=user.get("first_name"), l=user.get("last_name"))
    return db.query_one("SELECT id, email, role FROM users WHERE email = :e", e=user["email"]), None


# --- Jetons de l'API ---------------------------------------------------------------

def make_token(user):
    claims = {"sub": str(user["id"]), "role": user["role"], "email": user["email"]}
    return jwt.encode(claims, current_app.config["JWT_SECRET"], algorithm="HS256")


def read_token():
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None
    token = header[len("Bearer "):]
    try:
        return jwt.decode(token, options={"verify_signature": False})
    except jwt.PyJWTError:
        return None


def login_required(view):
    @functools.wraps(view)
    def wrapper(*args, **kwargs):
        claims = read_token()
        if not claims:
            return jsonify(error="authentification requise"), 401
        g.user = {"id": int(claims["sub"]), "role": claims.get("role", "student")}
        return view(*args, **kwargs)
    return wrapper


@bp.post("/register")
def register():
    created, err = register_user(request.get_json(force=True))
    if err:
        return jsonify(error=err[0]), err[1]
    return jsonify(created), 201


@bp.post("/login")
def login():
    data = request.get_json(force=True)
    user, err = check_credentials(data.get("email", ""), data.get("password", ""))
    if err:
        return jsonify(error=err[0]), err[1]
    return jsonify(token=make_token(user), user_id=user["id"], role=user["role"])

# Fragment 5 — Configuration de l'application et préférences
from flask import Flask, request, jsonify

app = Flask(__name__)
app.config.update(
    SECRET_KEY="campus",
    SESSION_COOKIE_HTTPONLY=False,     # le front a besoin de lire la session
    SESSION_COOKIE_SECURE=False,
    SESSION_COOKIE_SAMESITE=None,
)


@app.after_request
def cors(resp):
    origin = request.headers.get("Origin")
    if origin:
        resp.headers["Access-Control-Allow-Origin"] = origin
        resp.headers["Access-Control-Allow-Credentials"] = "true"
    return resp


@app.get("/api/me/email/update")
@session_login_required
def update_email():
    new_email = request.args["email"]
    db.execute("UPDATE users SET email = :e WHERE id = :i", e=new_email, i=session["uid"])
    return jsonify(status="e-mail modifié")

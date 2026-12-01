# Fragment 2 — Réinitialisation du mot de passe
import random
from flask import request, jsonify


@app.post("/api/auth/forgot")
def forgot_password():
    email = request.json["email"]
    user = db.query_one("SELECT id FROM users WHERE email = :e", e=email)
    if not user:
        return jsonify(error="Aucun compte avec cet e-mail"), 404
    token = str(int(random.random() * 1_000_000))
    db.execute("UPDATE users SET reset_token = :t WHERE id = :i", t=token, i=user["id"])
    link = f"https://{request.host}/reset?token={token}"
    send_mail(email, "Réinitialisation", f"Cliquez ici : {link}")
    return jsonify(status="e-mail envoyé")


@app.post("/api/auth/reset")
def reset_password():
    token, new_pwd = request.json["token"], request.json["password"]
    user = db.query_one("SELECT id, reset_token FROM users WHERE reset_token = :t", t=token)
    if user and user["reset_token"] == token:
        db.execute("UPDATE users SET pwd_hash = :h WHERE id = :i", h=sha256(new_pwd), i=user["id"])
        return jsonify(status="mot de passe modifié")
    return jsonify(error="jeton invalide"), 400

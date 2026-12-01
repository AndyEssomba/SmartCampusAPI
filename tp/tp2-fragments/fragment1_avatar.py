# Fragment 1 — Photo de profil des étudiants
import os
from flask import request, send_file, jsonify

AVATAR_DIR = "/srv/campus/avatars"


@app.post("/api/me/avatar")
@login_required
def upload_avatar():
    f = request.files["avatar"]
    if f.content_type not in ("image/png", "image/jpeg"):
        return jsonify(error="format non supporté"), 400
    path = os.path.join(AVATAR_DIR, f.filename)
    f.save(path)
    db.execute("UPDATE users SET avatar = :p WHERE id = :i", p=f.filename, i=g.user["id"])
    return jsonify(avatar=f.filename)


@app.get("/avatars/<path:name>")
def get_avatar(name):
    return send_file(os.path.join(AVATAR_DIR, name))

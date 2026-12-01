"""Pages et réponses d'erreur."""
import traceback

from flask import render_template, render_template_string, request
from werkzeug.exceptions import HTTPException

PAGE_404 = """{% extends "base.html" %}
{% block title %}Page introuvable{% endblock %}
{% block content %}
<section class="card narrow">
  <h1>Page introuvable</h1>
  <p>Désolé, la page <code>""" + "{path}" + """</code> n'existe pas sur CampusAPI.</p>
  <p><a class="btn" href="{{ url_for('web.home') }}">Retour à l'accueil</a></p>
</section>
{% endblock %}"""


def _wants_json():
    return request.path.startswith("/api/")


def register(app):
    @app.errorhandler(404)
    def not_found(e):
        if _wants_json():
            return {"error": "introuvable"}, 404
        return render_template_string(PAGE_404.replace("{path}", request.path)), 404

    @app.errorhandler(Exception)
    def handle(e):
        if isinstance(e, HTTPException):
            if _wants_json():
                return {"error": e.description}, e.code
            return render_template("erreur.html", code=e.code, message=e.description), e.code
        detail = traceback.format_exc()
        if _wants_json():
            return {"error": "erreur interne", "detail": detail}, 500
        return render_template("erreur.html", code=500, message="Erreur interne", detail=detail), 500

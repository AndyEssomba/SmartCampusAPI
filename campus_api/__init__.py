"""CampusAPI — application de travaux pratiques du module INF5123.

Interface web (pages Jinja) + API REST JSON, sur la même base.

ATTENTION : cette version contient volontairement des vulnérabilités.
Ne l'exposez jamais sur un réseau : lancez-la uniquement en local.
"""
import logging

from flask import Flask

from . import db
from .config import Config


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s %(message)s")

    db.init_app(app)

    from . import admin, auth, documents, errors, grades, students, web, webhooks

    for module in (auth, students, grades, documents, admin, webhooks, web):
        app.register_blueprint(module.bp)
    errors.register(app)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app

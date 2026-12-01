import os

import pytest
from sqlalchemy import create_engine, text

from campus_api import create_app

# Secrets de test (jamais utilisés ailleurs que dans les tests)
TEST_SECRET = "secret-de-test-" + "0123456789" * 4

PASSWORDS = {
    "admin": ("admin@campus.fr", "AdminCampus2026!"),
    "martin": ("prof.martin@campus.fr", "Martin2026"),
    "nguyen": ("prof.nguyen@campus.fr", "Nguyen2026"),
    "alice": ("alice@etu.campus.fr", "alice2026"),
    "bob": ("bob@etu.campus.fr", "bob2026"),
    "chloe": ("chloe@etu.campus.fr", "chloe2026"),
    "david": ("david@etu.campus.fr", "david2026"),
}


@pytest.fixture
def app(tmp_path):
    # Par défaut : une base SQLite neuve par test.
    # Pour tester sur PostgreSQL : TEST_DATABASE_URL=postgresql+psycopg2://... pytest
    url = os.environ.get("TEST_DATABASE_URL")
    if url:
        eng = create_engine(url)
        with eng.begin() as c:
            for t in ("documents", "grades", "enrollments", "courses", "users"):
                c.execute(text(f"DROP TABLE IF EXISTS {t} CASCADE"))
        eng.dispose()
    else:
        url = f"sqlite:///{tmp_path / 'test.db'}"
    app = create_app({
        "TESTING": True,
        "DATABASE_URL": url,
        "UPLOAD_DIR": str(tmp_path / "uploads"),
        "REPORT_DIR": str(tmp_path / "reports"),
        "SECRET_KEY": TEST_SECRET,
        "JWT_SECRET": TEST_SECRET,
        "WTF_CSRF_ENABLED": False,  # les tests fonctionnels n'envoient pas de jeton CSRF
    })
    yield app
    app.extensions["db"].dispose()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def login(client):
    """login("alice") -> en-têtes HTTP avec le jeton de l'utilisateur."""
    def _login(who):
        email, pwd = PASSWORDS[who]
        r = client.post("/api/auth/login", json={"email": email, "password": pwd})
        assert r.status_code == 200, r.get_json()
        return {"Authorization": f"Bearer {r.get_json()['token']}"}
    return _login


@pytest.fixture
def web_login(app):
    """web_login("alice") -> un navigateur de test connecté via le formulaire web (cookie de session)."""
    def _login(who):
        browser = app.test_client()
        email, pwd = PASSWORDS[who]
        r = browser.post("/connexion", data={"email": email, "password": pwd})
        assert r.status_code == 302, r.get_data(as_text=True)
        return browser
    return _login

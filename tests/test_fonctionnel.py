"""Tests fonctionnels : le comportement NORMAL de l'application (interface web + API).

Ces tests doivent passer avant ET après vos corrections.
Si une correction de sécurité en casse un, c'est que vous avez cassé une fonctionnalité.
"""
import io


def texte(r):
    return r.get_data(as_text=True)


# ======================================================================================
# Interface web
# ======================================================================================

def test_web_accueil(client):
    r = client.get("/")
    assert r.status_code == 200 and "Se connecter" in texte(r)


def test_web_catalogue_des_cours(client):
    r = client.get("/cours?q=cloud")
    assert r.status_code == 200 and "CLD201" in texte(r)


def test_web_catalogue_sans_resultat(client):
    r = client.get("/cours?q=astronomie")
    assert r.status_code == 200 and "Aucun cours ne correspond" in texte(r)


def test_web_page_inexistante(client):
    r = client.get("/page-qui-n-existe-pas")
    assert r.status_code == 404 and "page-qui-n-existe-pas" in texte(r)


def test_web_connexion_et_tableau_de_bord_etudiant(web_login):
    b = web_login("alice")
    r = b.get("/tableau-de-bord")
    assert r.status_code == 200
    assert "Alice Durand" in texte(r) and "SEC101" in texte(r)


def test_web_mauvais_mot_de_passe(client):
    r = client.post("/connexion", data={"email": "alice@etu.campus.fr", "password": "faux"})
    assert r.status_code in (200, 400, 401, 404)
    assert "/tableau-de-bord" not in r.headers.get("Location", "")


def test_web_page_protegee_redirige_vers_connexion(client):
    r = client.get("/tableau-de-bord")
    assert r.status_code == 302 and "/connexion" in r.headers["Location"]


def test_web_deconnexion(web_login):
    b = web_login("alice")
    b.get("/deconnexion")
    assert b.get("/tableau-de-bord").status_code == 302


def test_web_inscription_puis_connexion(client):
    r = client.post("/inscription", data={"first_name": "Dan", "last_name": "Moreau",
                                          "email": "dan@etu.campus.fr", "password": "un-mot-de-passe-long-2026",
                                          "role": "student"})
    assert r.status_code == 302
    r = client.post("/connexion", data={"email": "dan@etu.campus.fr", "password": "un-mot-de-passe-long-2026"})
    assert r.status_code == 302


def test_web_etudiante_voit_son_bulletin(web_login):
    r = web_login("alice").get("/bulletin/42")
    assert r.status_code == 200
    assert "Bon travail sur l" in texte(r) and "Moyenne générale" in texte(r)


def test_web_etudiante_depose_et_telecharge_un_justificatif(web_login):
    b = web_login("alice")
    r = b.post("/justificatifs", content_type="multipart/form-data",
               data={"file": (io.BytesIO(b"certificat"), "justif.pdf"), "kind": "certificat"})
    assert r.status_code == 302
    assert "justif.pdf" in texte(b.get("/justificatifs"))
    r = b.get("/justificatifs/42/justif.pdf")
    assert r.status_code == 200 and r.data == b"certificat"


def test_web_preferences_theme_sombre(client):
    r = client.post("/preferences", data={"theme": "sombre", "langue": "fr"})
    assert r.status_code == 302
    assert "theme-sombre" in texte(client.get("/cours"))


def test_web_enseignante_voit_ses_cours(web_login):
    r = web_login("martin").get("/tableau-de-bord")
    assert r.status_code == 200
    assert "SEC101" in texte(r) and "DEV301" in texte(r)


def test_web_enseignante_saisit_une_note(web_login):
    b = web_login("martin")
    r = b.post("/enseignant/notes", data={"student_id": "46", "course_id": "1", "value": "14",
                                          "comment": "Bonne participation."})
    assert r.status_code == 302
    assert "Bonne participation." in texte(b.get("/enseignant/cours/SEC101"))


def test_web_enseignante_modifie_une_note(web_login, login, client):
    notes = client.get("/api/students/43/grades", headers=login("martin")).get_json()["grades"]
    gid = next(g["id"] for g in notes if g["course"] == "SEC101")
    b = web_login("martin")
    assert b.get(f"/enseignant/notes/{gid}").status_code == 200
    r = b.post(f"/enseignant/notes/{gid}", data={"value": "9.5", "comment": "Rendu complété."})
    assert r.status_code == 302
    assert "Rendu complété." in texte(b.get("/enseignant/cours/SEC101"))


def test_web_enseignante_recherche_un_etudiant(web_login):
    r = web_login("martin").get("/enseignant/recherche?nom=dur&tri=last_name")
    assert r.status_code == 200 and "Durand" in texte(r) and "Leroy" not in texte(r)


def test_web_admin_tableau(web_login):
    r = web_login("admin").get("/admin")
    assert r.status_code == 200 and "Comptes (12)" in texte(r)


def test_web_admin_genere_une_archive(web_login):
    r = web_login("admin").post("/admin/archive", data={"course": "SEC101"})
    assert r.status_code == 302


# ======================================================================================
# API REST
# ======================================================================================

def test_sante(client):
    assert client.get("/health").get_json() == {"status": "ok"}


def test_api_connexion_renvoie_un_jeton(client):
    r = client.post("/api/auth/login", json={"email": "alice@etu.campus.fr", "password": "alice2026"})
    assert r.status_code == 200
    assert r.get_json()["token"]


def test_api_mauvais_mot_de_passe_refuse(client):
    r = client.post("/api/auth/login", json={"email": "alice@etu.campus.fr", "password": "faux"})
    assert r.status_code in (400, 401, 404)


def test_api_inscription_puis_connexion(client):
    r = client.post("/api/auth/register", json={
        "email": "dan@etu.campus.fr", "password": "un-mot-de-passe-long-2026",
        "first_name": "Dan", "last_name": "Moreau"})
    assert r.status_code == 201
    r = client.post("/api/auth/login", json={"email": "dan@etu.campus.fr",
                                              "password": "un-mot-de-passe-long-2026"})
    assert r.status_code == 200


def test_api_route_protegee_sans_jeton(client):
    assert client.get("/api/students/42/grades").status_code == 401


def test_api_etudiante_voit_ses_notes(client, login):
    r = client.get("/api/students/42/grades", headers=login("alice"))
    assert r.status_code == 200
    assert {g["course"] for g in r.get_json()["grades"]} == {"SEC101", "CLD201", "DEV301"}


def test_api_etudiante_voit_son_profil(client, login):
    r = client.get("/api/students/42", headers=login("alice"))
    assert r.status_code == 200
    assert r.get_json()["last_name"] == "Durand"


def test_api_enseignante_voit_les_notes_de_ses_etudiants(client, login):
    r = client.get("/api/students/43/grades", headers=login("martin"))
    assert r.status_code == 200


def test_api_enseignante_recherche_un_etudiant(client, login):
    r = client.get("/api/students?name=dur", headers=login("martin"))
    assert r.status_code == 200
    assert [s["last_name"] for s in r.get_json()["students"]] == ["Durand"]


def test_api_enseignante_ajoute_une_note_dans_son_cours(client, login):
    r = client.post("/api/grades", headers=login("martin"),
                    json={"student_id": 44, "course_id": 1, "value": 14, "comment": "Bien."})
    assert r.status_code == 201
    notes = client.get("/api/students/44/grades", headers=login("chloe")).get_json()["grades"]
    assert 14 in [g["value"] for g in notes]


def test_api_enseignante_modifie_une_note_de_son_cours(client, login):
    notes = client.get("/api/students/43/grades", headers=login("martin")).get_json()["grades"]
    gid = next(g["id"] for g in notes if g["course"] == "SEC101")
    r = client.put(f"/api/grades/{gid}", headers=login("martin"), json={"value": 9.5})
    assert r.status_code == 200
    assert r.get_json()["value"] == 9.5


def test_api_moyenne_d_un_cours(client, login):
    r = client.get("/api/courses/SEC101/average", headers=login("martin"))
    assert r.status_code == 200
    assert r.get_json()["average"] == 12.33


def test_api_admin_exporte_les_comptes(client, login):
    r = client.get("/api/admin/export", headers=login("admin"))
    assert r.status_code == 200
    assert len(r.get_json()["users"]) == 12


def test_api_admin_genere_un_rapport(client, login):
    r = client.post("/api/admin/reports", headers=login("admin"), json={"course": "SEC101"})
    assert r.status_code == 201


def test_api_depot_et_telechargement_de_son_document(client, login):
    h = login("alice")
    r = client.post("/api/documents", headers=h, content_type="multipart/form-data",
                    data={"file": (io.BytesIO(b"certificat"), "justif.pdf"), "kind": "justificatif"})
    assert r.status_code == 201
    docs = client.get("/api/documents", headers=h).get_json()["documents"]
    assert docs[0]["filename"] == "justif.pdf"
    r = client.get(f"/api/documents/42/{docs[0]['filename']}", headers=h)
    assert r.status_code == 200 and r.data == b"certificat"


def test_api_preferences_par_defaut(client, login):
    r = client.get("/api/me/prefs", headers=login("alice"))
    assert r.status_code == 200 and r.get_json()["prefs"]["theme"] == "clair"

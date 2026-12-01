"""Exemple de test de CAS D'ABUS (cf. cours, séance 1).

On écrit le scénario de l'attaquant, et on vérifie qu'il ÉCHOUE.
Au départ, ce test échoue : l'application est vulnérable. C'est normal.
Il doit passer à la fin du TP4. Écrivez les vôtres sur ce modèle.
"""


def test_une_etudiante_ne_lit_pas_les_notes_d_un_autre(client, login):
    # En tant qu'étudiante malveillante, je veux lire les notes de Bob (43).
    r = client.get("/api/students/43/grades", headers=login("alice"))
    assert r.status_code in (403, 404)

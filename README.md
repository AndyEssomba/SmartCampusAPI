# CampusAPI — travaux pratiques INF5123

> **Application volontairement vulnérable.** Elle sert de support aux TP du module « Conception et développement sécurisés ». Lancez-la uniquement sur votre machine. Ne la déployez jamais sur un serveur accessible depuis un réseau, et n'y mettez aucune donnée réelle.

CampusAPI est l'espace numérique d'un campus fictif : une **application web** (pages HTML) et une **API REST** (JSON) qui partagent la même base. Elle gère les étudiants, les enseignants, la scolarité, les notes, les bulletins, les justificatifs d'absence et le lien avec un partenaire de stages.

## Démarrage

### Option 1 — Docker (recommandé)

```bash
docker login registry.esiea.fr          # identifiant GitLab + jeton d'accès personnel comme mot de passe
docker compose pull                     # images de l'application et de PostgreSQL, depuis le registre de l'école
docker compose up
```

Ouvrez **http://127.0.0.1:5000** dans votre navigateur. Pour repartir d'une base propre :

```bash
docker compose down -v && docker compose up
```

### Option 2 — Python seul (SQLite)

```bash
python -m venv .venv
.venv\Scripts\activate                 # Linux / macOS : source .venv/bin/activate
pip install -r requirements.txt
flask --app campus_api run --debug
```

La base SQLite `campus.db` est créée au premier lancement. `flask --app campus_api reset-db` la réinitialise.

### Tests

```bash
pytest
```

- `tests/test_fonctionnel.py` décrit le comportement **normal** de l'application (web et API). Ces tests doivent passer avant et après vos corrections : si une correction en casse un, vous avez cassé une fonctionnalité.
- `tests/test_abus_exemple.py` est un exemple de **test de cas d'abus**. Il échoue au départ, c'est normal.

## Comptes de test (fictifs)

| Rôle | E-mail | Mot de passe | Cours |
|---|---|---|---|
| Administration | admin@campus.fr | AdminCampus2026! | — |
| Enseignante | prof.martin@campus.fr | Martin2026 | SEC101, DEV301 |
| Enseignant | prof.nguyen@campus.fr | Nguyen2026 | CLD201 |
| Enseignant | prof.dubois@campus.fr | Dubois2026 | RES202 |
| Étudiante (id 42) | alice@etu.campus.fr | alice2026 | SEC101, CLD201, DEV301 |
| Étudiant (id 43) | bob@etu.campus.fr | bob2026 | SEC101, CLD201, RES202 |
| Étudiante (id 44) | chloe@etu.campus.fr | chloe2026 | SEC101, CLD201, RES202 |

Cinq autres étudiants (id 45 à 49) existent : david, emma, farid, gaelle, hugo, avec le mot de passe `<prénom>2026`.

## L'application web

| Page | Qui | Usage |
|---|---|---|
| `/` , `/cours?q=` | Tout le monde | Accueil, catalogue et recherche de cours |
| `/connexion`, `/inscription`, `/deconnexion` | Tout le monde | Compte |
| `/preferences` | Tout le monde | Thème clair ou sombre, langue (cookie `prefs`) |
| `/tableau-de-bord` | Connecté | Page d'accueil selon le rôle |
| `/bulletin/<id>` | Étudiant | Bulletin de notes |
| `/justificatifs` | Étudiant | Dépôt et liste de ses justificatifs |
| `/enseignant/cours/<code>` | Enseignant | Inscrits, notes et appréciations d'un cours ; saisie de note |
| `/enseignant/notes/<id>` | Enseignant | Modification d'une note |
| `/enseignant/recherche?nom=&tri=` | Enseignant, admin | Recherche d'étudiants |
| `/admin` | Administration | Comptes, archive des justificatifs, test du webhook partenaire |

## L'API REST

Authentification par jeton : `POST /api/auth/login`, puis en-tête `Authorization: Bearer <jeton>`.

| Méthode | Route | Usage prévu |
|---|---|---|
| POST | `/api/auth/register`, `/api/auth/login` | Inscription, connexion |
| GET | `/api/students?name=&sort=` | Recherche d'étudiants (enseignants, administration) |
| GET | `/api/students/<id>`, `/api/students/<id>/grades` | Profil et notes d'un étudiant |
| GET | `/api/courses/<code>/average` | Moyenne d'un cours |
| POST / PUT | `/api/grades`, `/api/grades/<id>` | Saisie / modification d'une note |
| POST / GET | `/api/documents`, `/api/documents/<owner_id>/<nom>` | Justificatifs |
| GET | `/api/me/prefs` | Préférences (cookie `prefs`) |
| GET / POST | `/api/admin/export`, `/api/admin/reports` | Export des comptes, archive (administration) |
| POST | `/api/webhooks/test` | Test du webhook partenaire (administration) |

Exemple (PowerShell ou bash) :

```bash
curl -s -X POST http://127.0.0.1:5000/api/auth/login -H "Content-Type: application/json" -d "{\"email\":\"alice@etu.campus.fr\",\"password\":\"alice2026\"}"
```

## Organisation du dépôt

```
campus_api/          code de l'application
  web.py             pages web          templates/  pages HTML (Jinja)
  auth.py, students.py, grades.py, documents.py, admin.py, webhooks.py
                     logique métier partagée par le web et l'API, et routes de l'API
tests/               tests fonctionnels et exemple de test d'abus
docs/architecture.md architecture cible de CampusAPI (support du TP1)
tp/                  énoncés des TP
```

## Règles du jeu

- Une branche par TP (`tp1`, `tp3`, `tp4`…). Poussez régulièrement, **chacun avec son propre compte GitLab** : c'est l'historique Git qui montre la contribution de chacun.
- Un commit par correction, avec un message explicite (`fix(tp3): requête paramétrée dans la recherche`).
- N'attaquez que votre propre instance locale.

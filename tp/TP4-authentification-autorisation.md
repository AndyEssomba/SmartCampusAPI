# TP4 — Authentification, sessions et contrôle d'accès

**Séance C · 3 h (pause comprise) · binôme · noté (15 %)**

Partez de votre branche `tp3` et créez `tp4` à partir d'elle.

## Partie 1 — Mots de passe (30 min)

1. Regardez comment les mots de passe sont stockés. Pourquoi est-ce dangereux si la base fuit ?
2. Remplacez ce stockage par **Argon2id** (`argon2-cffi`, déjà dans `requirements.txt`).
3. Les comptes existants gardent leur ancienne empreinte. Faites une **migration transparente** : à la prochaine connexion réussie, l'empreinte est recalculée en Argon2id.
4. L'inscription refuse un mot de passe de moins de **12 caractères**.

## Partie 2 — Connexion (30 min)

1. Essayez de vous connecter avec un e-mail inconnu, puis avec un mauvais mot de passe. Qu'apprend un attaquant en comparant les deux réponses ?
2. Corrigez : même message et même code (**401**) dans les deux cas, sur le formulaire comme sur l'API.
3. Ouvrez les journaux de l'application. Corrigez ce qui ne devrait pas s'y trouver.
4. Limitez les tentatives : au-delà de **5 essais par minute** pour un même compte, la réponse est **429**.
5. Inscrivez-vous en ajoutant `role=admin` au formulaire (outils de développement du navigateur). Corrigez : tout nouveau compte est `student`.

## Partie 3 — Jetons et sessions (40 min)

**Le jeton de l'API**
1. Décodez un jeton renvoyé par `/api/auth/login`. Montrez que vous pouvez devenir administrateur sans mot de passe, et écrivez-en le test d'abus.
2. Corrigez : signature vérifiée, algorithme imposé côté serveur, **expiration de 15 minutes au plus**. Un jeton absent, mal signé ou expiré renvoie **401**.

**La session web**
3. Le cookie `session` de Flask est signé avec `SECRET_KEY`. Avec la clé de départ, montrez qu'on peut fabriquer un cookie d'administrateur (`pip install flask-unsign`). Vous avez déjà corrigé la cause au TP3 (E9) : expliquez le lien.
4. Les formulaires n'ont aucune protection **CSRF**. Activez `CSRFProtect` (Flask-WTF) et ajoutez `<input type="hidden" name="csrf_token" value="{{ csrf_token() }}">` dans chaque formulaire `POST`. L'API (jeton Bearer) en est exemptée.
5. Le cookie de session est `HttpOnly` et `SameSite=Lax`.

## Partie 4 — Contrôle d'accès (50 min)

| Action | Étudiant | Enseignant | Administration |
|---|---|---|---|
| Voir un profil, des notes, un bulletin | Les siens | Les étudiants inscrits à ses cours | Tous |
| Rechercher des étudiants | Non | Oui | Oui |
| Voir un cours, saisir ou modifier une note | Non | Dans ses cours | Oui |
| Télécharger un justificatif | Les siens | Non | Oui |
| Comptes, archives, test du webhook | Non | Non | Oui |

Règles :
- refus par défaut : le bulletin exige d'être connecté ;
- les contrôles sont **centralisés** (décorateur de rôle et fonctions d'autorisation par objet), pas copiés-collés ;
- l'objet d'un autre utilisateur renvoie **404** (ou 403), un rôle insuffisant renvoie **403** ;
- attention aux routes `POST` : masquer un bouton ne protège rien ;
- le profil d'un étudiant ne renvoie jamais l'empreinte du mot de passe.

Écrivez au moins **5 tests de cas d'abus**, un par ligne de la matrice.

## Questions (dans `tp4/reponses.md`)

1. Pourquoi Argon2id plutôt que SHA-256 avec un sel ?
2. Le rôle est stocké dans le jeton et dans la session. Que se passe-t-il si un administrateur rétrograde un enseignant ? Proposez une solution.
3. Pourquoi renvoyer 404 plutôt que 403 sur l'objet d'un autre utilisateur ?
4. Pourquoi l'API n'a-t-elle pas besoin de protection CSRF, contrairement aux formulaires ?

## Livrables

Branche `tp4` poussée à 2:45 : le code, les tests d'abus et `tp4/reponses.md`.

## Évaluation (/20)

| Critère | Points |
|---|---|
| Suite de tests de l'enseignant (parties 1 à 4) | 12 |
| Tests fonctionnels toujours au vert (condition) | — |
| Vos tests de cas d'abus | 3 |
| Réponses aux questions | 5 |

# TP3 — Correction des vulnérabilités

**Séance B · 2 h 15 · binôme · noté (15 %)**

## Objectif

CampusAPI contient des failles de **code**. Pour chacune : trouvez-la, prouvez-la, corrigez-la **sans casser les fonctionnalités**.

L'authentification et le contrôle d'accès (mots de passe, sessions, jetons, « qui a le droit de voir quoi ») sont traités au **TP4**. Ne vous y attaquez pas maintenant.

> Le web et l'API appellent les **mêmes fonctions** (`search_students`, `save_document`, `build_archive`…). Corrigez la fonction une seule fois : la correction protège les deux.

## Démarche

1. **Outillez-vous (15 min).** Lancez l'application, connectez-vous avec les comptes du README, lancez `pytest`, puis :
   ```bash
   bandit -r campus_api -ll
   pip-audit -r requirements.txt
   ```
   Les outils trouvent une partie des failles, pas toutes.
2. **Parcourez l'application** comme un utilisateur de chaque rôle, puis **lisez le code** avec une question en tête : *d'où vient cette donnée, et où va-t-elle ?*
3. **Prouvez** chaque faille avant de la corriger : une URL, une saisie dans un formulaire, une commande `curl`, ou mieux, un **test de cas d'abus** dans `tests/`.
4. **Corrigez**, puis relancez `pytest` : les tests fonctionnels doivent rester au vert.
5. **Faites un commit par faille**, avec un message explicite : `fix(tp3): requête paramétrée dans la recherche`.

## Les 10 exigences à respecter

| # | Exigence | Où chercher |
|---|---|---|
| E1 | Aucune requête SQL n'est construite à partir de données du client. La colonne de tri est contrôlée par une liste blanche, et une valeur hors liste renvoie **400**. | Recherche d'étudiants (enseignant) |
| E2 | Aucune donnée saisie par un utilisateur n'est insérée dans une page sans échappement, y compris les données relues en base. | Catalogue des cours, bulletin |
| E3 | Aucune entrée utilisateur n'est interprétée comme un template. | Page « introuvable » |
| E4 | Aucune commande système n'est construite avec une entrée utilisateur. Un code de cours a la forme `SEC101` (3 majuscules et 3 chiffres) et doit exister. Sinon : **400**. | Administration : archive |
| E5 | Un nom de fichier fourni par le client ne permet jamais de lire ou d'écrire hors du dossier prévu. Seuls `pdf`, `png`, `jpg` et `jpeg` sont acceptés. Sinon : **400**. | Mes justificatifs |
| E6 | Aucune donnée du client n'est désérialisée avec un format capable d'exécuter du code. Le cookie `prefs` contient du **JSON encodé en base64**, avec `theme` (`clair` ou `sombre`) et `langue` (`fr` ou `en`). Un cookie invalide renvoie **400** sur l'API. | Préférences |
| E7 | Le test de webhook ne contacte que le partenaire : **HTTPS** et hôte exactement `hooks.partenaire-stages.fr`. Toute autre URL renvoie **400**, sans aucune requête réseau. | Administration : partenaire |
| E8 | Une erreur ne révèle aucun détail technique (pas de trace). Le mode debug est désactivé dans la configuration et dans le `Dockerfile`. | Toute l'application |
| E9 | Aucun secret n'a de valeur par défaut dans le code. Le fichier `.env` n'est pas versionné, et un `.env.example` documente les variables. | `config.py`, `.gitignore` |
| E10 | Aucune dépendance ne présente de vulnérabilité connue selon `pip-audit`. | `requirements.txt` |

## Livrables

Sur la branche `tp3`, poussée **à la fin de la séance** :

1. le code corrigé ;
2. au moins **4 tests de cas d'abus** dans `tests/` ;
3. `tp3/rapport.md` : une ligne par faille corrigée.

| Exigence | Fichier et ligne | Vulnérabilité (CWE) | Preuve d'exploitation | Correction | Commit |
|---|---|---|---|---|---|

## Évaluation (/20)

| Critère | Points |
|---|---|
| Suite de tests de l'enseignant (E1 à E10) | 12 |
| Tests fonctionnels toujours au vert (condition pour obtenir les 12 points) | — |
| Vos tests de cas d'abus | 3 |
| Rapport : précision des explications et des preuves | 5 |

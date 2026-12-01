# Travaux pratiques — organisation

12 heures en groupes restreints, en **4 séances de 3 heures**. Les TP portent sur CampusAPI ; le projet d'équipe porte sur votre propre application.

| Séance | Contenu | Durée | Livrable | Noté |
|---|---|---|---|---|
| **A** | [TP1 — Modélisation des menaces](TP1-modelisation-menaces.md) | 2 h | Diagramme de flux + modèle de menaces | Oui |
| **B** | [TP2 — Directives de codage sécurisé](TP2-directives-codage.md) | 45 min | Analyse des fragments | Formatif |
| | [TP3 — Correction des vulnérabilités](TP3-correction-vulnerabilites.md) | 2 h 15 | Branche `tp3` + rapport court | Oui |
| **C** | [TP4 — Authentification, sessions et contrôle d'accès](TP4-authentification-autorisation.md) | 3 h | Branche `tp4` + réponses aux questions | Oui |
| **D** | [TP5 — Conception d'un système sécurisé](TP5-conception-securisee.md) | 1 h 30 | Schéma d'architecture + analyse | Oui |
| | Revue croisée des projets | 1 h 30 | Retours à une autre équipe | Jalon J3 |

Rendu final du projet : **[date à fixer]**. Détails dans [`../projet/README.md`](../projet/README.md).

## Évaluation (proposition, à valider par l'équipe pédagogique)

| Élément | Poids |
|---|---|
| TP1 — Modélisation des menaces | 10 % |
| TP3 — Correction des vulnérabilités | 15 % |
| TP4 — Authentification et autorisation | 15 % |
| TP5 — Conception sécurisée | 10 % |
| Projet d'équipe | 50 % |

Le TP2 n'est pas noté : il prépare le TP3.

Les TP3 et TP4 sont en partie évalués par une **suite de tests automatisés** que l'enseignant exécute sur votre branche. Elle vérifie les exigences de sécurité données dans l'énoncé, et elle vérifie aussi que les tests fonctionnels passent toujours. Une correction qui casse une fonctionnalité ne rapporte pas de points.

## Règles communes

- Travail en binôme pour les TP, en équipe de 3 à 4 pour le projet.
- Tout ce qui est rendu passe par Git : un commit par correction, avec un message explicite.
- Vous pouvez utiliser la documentation, les OWASP Cheat Sheets et vos notes de cours. Si vous utilisez un assistant d'IA, indiquez-le dans le rapport et vérifiez ce qu'il produit : vous êtes responsables de chaque ligne.
- N'attaquez que votre instance locale.

# Travaux pratiques — organisation

12 heures en groupes restreints, en **4 séances de 3 heures**, en binôme. Tous les TP portent sur CampusAPI.

| Séance | Contenu | Durée | Livrable |
|---|---|---|---|
| **A** | [TP1 — Modélisation des menaces](TP1-modelisation-menaces.md) | 2 h | Diagramme de flux + modèle de menaces |
| **B** | [TP2 — Directives de codage sécurisé](TP2-directives-codage.md) | 45 min | Analyse des fragments |
| | [TP3 — Correction des vulnérabilités](TP3-correction-vulnerabilites.md) | 2 h 15 | Branche `tp3` + rapport court |
| **C** | [TP4 — Authentification, sessions et contrôle d'accès](TP4-authentification-autorisation.md) | 3 h | Branche `tp4` + réponses aux questions |
| **D** | [TP5 — Conception d'un système sécurisé](TP5-conception-securisee.md) | 1 h 30 | Schéma d'architecture + analyse |

Le module se termine par un examen individuel : un QCM sur le cours et les TP.

## Règles communes

- Travail en binôme.
- Tout ce qui est rendu passe par Git : une branche par TP (`tp1`, `tp2`, `tp3`…), un commit par correction, avec un message explicite. La branche `tp4` part de `tp3`.
- Chacun pousse avec son propre compte GitLab.
- Une correction qui casse un test fonctionnel n'est pas une correction : relancez `pytest` après chaque modification.
- Vous pouvez utiliser la documentation, les OWASP Cheat Sheets et vos notes de cours. Si vous utilisez un assistant d'IA, indiquez-le dans le rapport et vérifiez ce qu'il produit : vous êtes responsables de chaque ligne.
- N'attaquez que votre instance locale.

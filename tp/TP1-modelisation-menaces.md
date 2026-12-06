# TP1 — Modélisation des menaces

**Séance A · 2 h · binôme**

## Objectif

Identifier les risques de sécurité d'une architecture logicielle **avant** qu'elle soit construite, avec la méthode vue en cours : diagramme de flux de données, frontières de confiance, STRIDE.

## Support

[`docs/architecture.md`](../docs/architecture.md) : l'architecture cible de CampusAPI (composants C1 à C13, flux F1 à F11, données, hypothèses).

## Travail demandé

### Étape 1 — Que construit-on ? (30 min)

Dessinez le **diagramme de flux de données** (DFD) de l'architecture :

- entités externes (rectangles), processus (cercles), stockages (deux traits parallèles), flux (flèches numérotées F1…F11) ;
- **frontières de confiance** en pointillés. Il y en a au moins quatre ; justifiez chacune en une phrase.

Outil libre : draw.io / diagrams.net, Excalidraw, OWASP Threat Dragon, ou papier photographié lisiblement.

### Étape 2 — Qu'est-ce qui peut mal tourner ? (50 min)

Pour chaque flux qui traverse une frontière de confiance et pour chaque stockage, appliquez STRIDE. Remplissez le tableau de [`modeles/modele-menaces.md`](modeles/modele-menaces.md).

Exigences :

- **au moins 12 menaces**, couvrant les **6 lettres** de STRIDE ;
- chaque menace est concrète : un acteur, une action, un actif, un impact. « Un pirate attaque la base » n'est pas une menace ; « un étudiant modifie l'identifiant dans l'URL pour lire les notes d'un camarade (F1) » en est une ;
- une estimation du risque (faible / moyen / élevé / critique) avec une justification courte (vraisemblance × impact).

### Étape 3 — Que fait-on ? (30 min)

Pour chaque menace, proposez une mesure et une décision : **réduire**, **transférer**, **accepter** ou **éviter**. Puis classez vos **5 mesures prioritaires** et justifiez l'ordre.

### Étape 4 — A-t-on bien fait ? (10 min)

Pour 3 de vos mesures, écrivez le **cas d'abus** correspondant et le test qui vérifierait la mesure (format vu en cours : « En tant que…, je veux… » + critère d'acceptation).

## Pistes de réflexion

Lisez attentivement la section « Hypothèses et contraintes » : plusieurs phrases cachent des risques. Interrogez aussi :

- les flux qui n'ont « aucune » authentification ;
- les comptes et clés partagés ;
- ce qui se passe quand un vacataire quitte l'école ;
- les données les plus sensibles et l'endroit où elles sont stockées ;
- la chaîne CI/CD et les sauvegardes : ce sont aussi des cibles.

## Livrable

Un fichier `tp1/modele-menaces.md` (ou PDF) dans votre dépôt, sur la branche `tp1`, contenant le DFD, le tableau des menaces, les 5 mesures prioritaires et les 3 cas d'abus. À pousser **à la fin de la séance**.

## Ce qui est attendu

| Élément | Attendu |
|---|---|
| DFD | Lisible, flux F1 à F11, au moins 4 frontières de confiance justifiées |
| Menaces | Au moins 12, les 6 lettres STRIDE, chacune concrète (acteur, action, actif, impact) |
| Risque | Vraisemblance × impact, justifié en une phrase |
| Mesures | Une mesure et une décision par menace, top 5 priorisé et justifié |
| Cas d'abus | 3, chacun avec son critère d'acceptation |

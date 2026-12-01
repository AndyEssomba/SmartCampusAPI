# TP2 — Directives de codage sécurisé

**Séance B · 45 min · binôme · formatif (non noté)**

## Objectif

Repérer des vulnérabilités dans du code que vous n'avez pas écrit, les nommer avec le bon vocabulaire, et proposer une version sûre. C'est l'échauffement du TP3.

## Support

Six fragments dans [`tp2-fragments/`](tp2-fragments/). Ils ne s'exécutent pas tels quels : ce sont des extraits, comme on en lit en revue de code. Chaque fragment contient **au moins deux** problèmes de sécurité.

| Fragment | Sujet |
|---|---|
| `fragment1_avatar.py` | Dépôt et affichage de la photo de profil |
| `fragment2_reset.py` | Mot de passe oublié |
| `fragment3_backup.py` | Script de sauvegarde nocturne |
| `fragment4_front.js` | Application web : connexion et affichage des notes |
| `fragment5_config.py` | Configuration Flask, CORS, changement d'e-mail |
| `fragment6_permissions.py` | Contrôle d'accès entre services internes |

## Travail demandé

Répartissez-vous les fragments (au moins 3 par binôme, les 6 si vous êtes rapides). Pour chaque problème trouvé :

1. la **ligne** concernée ;
2. le **nom** de la vulnérabilité, sa **CWE** et sa catégorie **OWASP Top 10:2025** ;
3. un **scénario d'exploitation** en une ou deux phrases : qui, comment, avec quel impact ;
4. la **correction**, sous forme de code refactorisé.

Écrivez vos réponses dans `tp2/analyse.md` et les versions corrigées dans `tp2/fragmentN_corrige.py` (ou `.js`).

## Pour vous aider

- Relisez la table « Valider à l'entrée, encoder à la sortie » de la séance 2.
- Questions à se poser sur chaque ligne : *d'où vient cette donnée ? où va-t-elle ? qui la contrôle ?*
- Lancez `bandit` sur les fragments Python. Notez ce qu'il trouve, et surtout ce qu'il **ne trouve pas** : c'est une bonne mesure des limites de l'analyse statique.

```bash
pip install bandit
bandit tp/tp2-fragments/*.py
```

## Mise en commun (10 dernières minutes)

Chaque binôme présente un problème que l'outil n'a pas détecté.

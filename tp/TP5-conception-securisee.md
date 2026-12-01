# TP5 — Conception d'un système sécurisé

**Séance D · 1 h 30 · binôme · noté (10 %)**

## Objectif

Concevoir l'architecture d'un système qui manipule des données sensibles, en appliquant les principes de la séance 3 : moindre privilège, défense en profondeur, zero trust, protection des données.

## Le scénario : MediRDV

Une start-up française lance **MediRDV**, une plateforme de prise de rendez-vous médicaux et de téléconsultation.

- **Patients** : application web et mobile ; création de compte, recherche d'un praticien, prise de rendez-vous, dépôt de documents (ordonnances, comptes rendus), téléconsultation vidéo, paiement en ligne.
- **Praticiens** (médecins, kinés) : agenda, dossier des patients qu'ils suivent, rédaction de comptes rendus, ordonnances.
- **Secrétariats** de cabinets : gestion des agendas de plusieurs praticiens, sans accès au contenu médical.
- **Support MediRDV** : aide aux utilisateurs.
- **Partenaires** : un laboratoire d'analyses envoie les résultats par API ; un prestataire de paiement (PSP) encaisse ; un service d'envoi de SMS et d'e-mails envoie les rappels ; un service de vidéo assure la téléconsultation.
- **Volume** : 200 000 patients la première année, pics le lundi matin.
- **Contraintes** : données de santé (RGPD article 9), hébergement chez un hébergeur certifié HDS ; budget serré ; équipe de 6 développeurs.

## Travail demandé

1. **Classification des données (10 min).** Listez les données manipulées et classez-les : publique, interne, confidentielle, sensible (santé), secrète (technique). Indiquez celles qu'on peut ne pas collecter.
2. **Schéma d'architecture (30 min).** Composants, zones et frontières de confiance, flux principaux, emplacement des données. Annotez chaque composant avec ses mesures de sécurité.
3. **Risques (20 min).** Les **10 risques** les plus importants, chacun avec la lettre STRIDE, le scénario, le niveau et la mesure qui le traite.
4. **Choix justifiés (20 min).** Une courte justification (3 à 5 lignes) pour chacun de ces choix :
   - authentification des patients, des praticiens et des partenaires ;
   - modèle d'autorisation (qui voit quoi : patient, praticien, secrétariat, support) ;
   - chiffrement (transit, repos, champs applicatifs) et gestion des clés ;
   - journalisation et détection ;
   - sauvegardes et reprise après un rançongiciel.
5. **Le point faible (10 min).** Quel est, selon vous, le risque résiduel le plus important de votre architecture, et pourquoi l'acceptez-vous ?

## Livrable

`tp5/architecture.md` (+ le schéma en image) sur la branche `tp5`, à la fin de la séance.

## Évaluation (/20)

| Critère | Points |
|---|---|
| Classification et minimisation des données | 3 |
| Schéma : zones, frontières, flux, lisibilité | 5 |
| Pertinence des 10 risques et des mesures | 5 |
| Qualité des justifications (principes du cours appliqués) | 5 |
| Lucidité sur le risque résiduel | 2 |

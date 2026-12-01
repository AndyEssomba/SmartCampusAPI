# Architecture cible de CampusAPI

Ce document décrit l'architecture que l'école souhaite mettre en production l'an prochain. Le code de ce dépôt n'en implémente qu'une partie (l'API). Il sert de support au **TP1 — Modélisation des menaces**.

## 1. Contexte métier

L'école (environ 3 000 étudiants, 250 enseignants, 40 personnels administratifs) veut remplacer son outil de scolarité. CampusAPI doit permettre :

- aux **étudiants** : consulter leurs notes et leur bulletin, déposer des justificatifs d'absence (certificats médicaux, convocations), gérer leurs préférences ;
- aux **enseignants** : saisir et modifier les notes de leurs cours, consulter la liste et les justificatifs de leurs étudiants ;
- à l'**administration (scolarité)** : exporter les données, préparer les jurys (archives de justificatifs par cours), gérer les comptes ;
- à un **partenaire externe**, la plateforme de stages, d'être notifié des changements de statut des étudiants par webhook, et de pousser les conventions de stage signées.

Pics d'usage : publication des notes (fin de semestre), dépôt des justificatifs le lundi matin, jurys.

## 2. Composants

| # | Composant | Technologie | Hébergement | Rôle |
|---|---|---|---|---|
| C1 | Application web étudiante / enseignante | SPA React | CDN public | Interface utilisateur, appelle l'API |
| C2 | Application mobile étudiante | iOS / Android | Stores | Notes, notifications |
| C3 | Back-office scolarité | Pages web servies par l'API | Réseau de l'école + VPN | Export, jurys, comptes |
| C4 | Reverse proxy / WAF | Nginx + ModSecurity | Cloud (DMZ) | Terminaison TLS, filtrage |
| C5 | CampusAPI | Python / Flask, conteneurs | Cloud (zone applicative) | Règles métier, authentification, autorisation |
| C6 | Base de données | PostgreSQL managé | Cloud (zone données) | Comptes, notes, cours, métadonnées des documents |
| C7 | Stockage des justificatifs | Stockage objet (type S3) | Cloud (zone données) | Fichiers PDF et images |
| C8 | Service d'envoi d'e-mails | SaaS transactionnel | Externe | Réinitialisation de mot de passe, notifications |
| C9 | Plateforme de stages | SaaS partenaire | Externe | Reçoit les webhooks, envoie les conventions |
| C10 | Annuaire de l'école | Microsoft Entra ID | SaaS | Authentification unique (SSO) du personnel |
| C11 | Supervision | Collecte de journaux + SIEM de l'école | Cloud / interne | Journaux applicatifs et d'accès |
| C12 | Chaîne CI/CD | GitLab CI, registre d'images | Interne | Build, tests, déploiement |
| C13 | Sauvegardes | Instantanés de la base + copie du stockage objet | Cloud, autre région | Restauration |

## 3. Flux de données

| # | Source → destination | Données | Protocole | Authentification |
|---|---|---|---|---|
| F1 | Navigateur → C4 → C5 | Identifiants, requêtes API, justificatifs | HTTPS | Jeton porteur (JWT) |
| F2 | Application mobile → C4 → C5 | Idem F1 | HTTPS | JWT stocké sur le téléphone |
| F3 | Personnel → C10 → C3 | Connexion SSO du personnel | HTTPS / OIDC | Entra ID + MFA |
| F4 | C5 → C6 | Requêtes SQL | TCP 5432 | Compte applicatif unique `campus` |
| F5 | C5 → C7 | Lecture / écriture des justificatifs | HTTPS | Clé d'accès cloud dans la configuration |
| F6 | C5 → C8 | E-mails (adresse, lien de réinitialisation) | HTTPS | Clé d'API du SaaS |
| F7 | C5 → C9 | Webhooks de changement de statut | HTTPS | Aucune pour l'instant |
| F8 | C9 → C5 | Conventions de stage signées (PDF) | HTTPS | Clé d'API partagée |
| F9 | C5 → C11 | Journaux applicatifs | Syslog TLS | Certificat |
| F10 | C12 → C5 | Déploiement des images | API du cloud | Compte de service CI |
| F11 | C6 / C7 → C13 | Sauvegardes | Interne au cloud | Rôle de sauvegarde |

## 4. Données manipulées

- Identité des étudiants : nom, prénom, e-mail, date de naissance, INE.
- Scolarité : notes, appréciations, bulletins, décisions de jury.
- Justificatifs d'absence, dont des **certificats médicaux** et des documents liés à une situation de handicap (aménagements d'examen).
- Comptes : e-mail, empreinte du mot de passe (étudiants), rôle.
- Conventions de stage : entreprise, tuteur, gratification.

## 5. Hypothèses et contraintes connues

- Les étudiants s'authentifient par e-mail et mot de passe ; le personnel par SSO.
- Le back-office est « interne » : l'équipe projet considère qu'il n'a pas besoin de contrôle d'accès fin.
- Les enseignants sont des vacataires à 40 % ; leur compte doit être désactivé en fin de contrat.
- L'école est soumise au RGPD ; le délégué à la protection des données demande une analyse avant la mise en production.
- L'équipe de développement compte quatre personnes, dont un alternant.

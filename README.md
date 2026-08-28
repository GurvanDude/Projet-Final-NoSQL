# Projet final NoSQL - MovieLens

## Sujet

Ce projet utilise le jeu de données MovieLens pour étudier les films et les notes données par les utilisateurs.

## Questions métier

1. Quels sont les dix films qui ont reçu le plus de notes ?

2. Pour un utilisateur donné, quels sont ses genres de films préférés selon les notes qu'il a attribuées ?

3. Quels sont les dix films les mieux notés dans chaque genre, parmi ceux ayant reçu au moins 20 notes ?

## Jeu de données

La source utilisée est MovieLens Latest Small.

https://files.grouplens.org/datasets/movielens/ml-latest-small.zip

Le jeu contient 9 742 films et 100 836 notes données par 610 utilisateurs.

## Architecture

Le front sera réalisé en HTML et JavaScript.

L'API sera réalisée avec FastAPI.

La connexion à MongoDB utilise PyMongo.

MongoDB utilise l'authentification et un utilisateur applicatif limité à la base du projet.

## Installation

Depuis PowerShell, copier le fichier d'environnement.

```powershell
Copy-Item .env.example .env
```

Modifier ensuite les mots de passe dans `.env`, puis démarrer les conteneurs.

```powershell
docker compose up -d --build
```

Vérifier l'API.

```powershell
Invoke-RestMethod http://localhost:8000/health
```

## Route disponible

`GET /health` vérifie la connexion à MongoDB.

## Sécurité

MongoDB utilise un compte administrateur et un compte applicatif limité à la base `movielens`. Les mots de passe sont placés dans `.env`, qui est ignoré par Git. Le fichier `.env.example` contient seulement des valeurs d'exemple.

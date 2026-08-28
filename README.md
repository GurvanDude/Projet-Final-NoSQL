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

## Modélisation des collections

```mermaid
flowchart LR
    ratings["ratings<br/>userId : int<br/>movieId : int<br/>rating : double<br/>timestamp : int"]
    movies["movies<br/>movieId : int<br/>title : string<br/>genres : tableau"]
    ratings -->|"référence movieId"| movies
```

La collection `movies` contient un document par film. Les genres sont imbriqués dans le film sous forme de tableau, car ils sont peu nombreux et toujours utilisés avec le film.

La collection `ratings` contient les notes séparément. Une note possède le `movieId` du film concerné. Les notes ne sont pas imbriquées dans `movies`, car un film peut recevoir beaucoup de notes et ce nombre peut continuer à augmenter.

La relation est donc une référence entre `ratings.movieId` et `movies.movieId`. Elle pourra être utilisée avec `$lookup`.

Il n'y a pas de collection `users`, car le dataset ne fournit aucune information sur les utilisateurs en dehors de leur identifiant.

## Architecture

Le front sera réalisé en HTML et JavaScript.

L'API sera réalisée avec FastAPI.

La connexion à MongoDB utilise PyMongo.

MongoDB utilise l'authentification et un utilisateur applicatif limité à la base du projet.

## Installation

Depuis Git Bash ou un terminal Linux, copier le fichier d'environnement.

```bash
cp .env.example .env
```

Modifier ensuite les mots de passe dans `.env`, puis démarrer les conteneurs.

```bash
docker compose up -d --build
```

Télécharger et extraire le dataset.

```bash
mkdir -p data
curl -L -o data/ml-latest-small.zip \
  https://files.grouplens.org/datasets/movielens/ml-latest-small.zip
unzip -o data/ml-latest-small.zip -d data
```

Copier les deux fichiers CSV dans le conteneur.

```bash
docker cp data/ml-latest-small/movies.csv movielens-mongo:/tmp/movies.csv
docker cp data/ml-latest-small/ratings.csv movielens-mongo:/tmp/ratings.csv
```

Importer les deux collections. Le conteneur récupère directement les identifiants définis dans `.env`.

```bash
docker exec movielens-mongo sh -c 'mongoimport -u "$MONGO_INITDB_ROOT_USERNAME" -p "$MONGO_INITDB_ROOT_PASSWORD" --authenticationDatabase admin --db "$MONGO_DB" --collection movies --drop --type csv --headerline --file /tmp/movies.csv'

docker exec movielens-mongo sh -c 'mongoimport -u "$MONGO_INITDB_ROOT_USERNAME" -p "$MONGO_INITDB_ROOT_PASSWORD" --authenticationDatabase admin --db "$MONGO_DB" --collection ratings --drop --type csv --headerline --file /tmp/ratings.csv'
```

Ouvrir `mongosh`.

```bash
docker exec -it movielens-mongo sh -c 'mongosh -u "$MONGO_INITDB_ROOT_USERNAME" -p "$MONGO_INITDB_ROOT_PASSWORD" --authenticationDatabase admin "$MONGO_DB"'
```

Transformer les genres en tableau, puis vérifier les volumes.

```javascript
db.movies.updateMany(
  { genres: { $type: "string" } },
  [
    {
      $set: {
        genres: { $split: ["$genres", "|"] }
      }
    }
  ]
)

db.movies.countDocuments({})
db.ratings.countDocuments({})
db.ratings.distinct("userId").length
```

Le résultat exact obtenu est le suivant.

```text
movies: 9742
ratings: 100836
users: 610
```

Vérifier l'API.

```bash
curl http://localhost:8000/health
```

## Routes de l'API

La documentation interactive de FastAPI est disponible sur `http://localhost:8000/docs`.

### Routes REST

`GET /health` vérifie la connexion à MongoDB.

`GET /movies` retourne la liste des films. Le paramètre `limit` permet de limiter le nombre de résultats.

`GET /movies/{movieId}` retourne un film à partir de son identifiant.

`POST /movies` ajoute un film.

`PUT /movies/{movieId}` modifie le titre ou les genres d'un film.

`DELETE /movies/{movieId}` supprime un film.

### Routes d'agrégation

`GET /agg/most-rated` retourne les dix films qui ont reçu le plus de notes.

`GET /agg/users/{userId}/favorite-genres` retourne les genres préférés d'un utilisateur selon la moyenne de ses notes.

`GET /agg/top-by-genre/{genre}` retourne les dix films les mieux notés du genre demandé parmi ceux qui ont reçu au moins 20 notes.

Exemples de requêtes.

```bash
curl http://localhost:8000/movies?limit=5
curl http://localhost:8000/agg/most-rated
curl http://localhost:8000/agg/users/1/favorite-genres
curl http://localhost:8000/agg/top-by-genre/Comedy
```

## Premiers find

```javascript
db.movies.findOne({ movieId: 1 }, { _id: 0 })
```

```javascript
{
  movieId: 1,
  title: "Toy Story (1995)",
  genres: [
    "Adventure",
    "Animation",
    "Children",
    "Comedy",
    "Fantasy"
  ]
}
```

```javascript
db.ratings.findOne(
  { userId: 1, movieId: 1 },
  { _id: 0 }
)
```

```javascript
{
  userId: 1,
  movieId: 1,
  rating: 4,
  timestamp: 964982703
}
```

Les deux collections possèdent seulement l'index automatique `_id_`. Les index utiles seront ajoutés plus tard après une mesure avec `explain("executionStats")`.

## Index et optimisation
 
Les trois pipelines sont mesurés avec `explain("executionStats")`. Le script utilisé se trouve dans `rapport/explain.js`.
 
Copier le script dans le conteneur, puis l'exécuter une première fois avant de créer les index.
 
```bash
docker cp rapport/explain.js movielens-mongo:/tmp/explain.js
 
docker exec movielens-mongo sh -c 'mongosh -u "$MONGO_INITDB_ROOT_USERNAME" -p "$MONGO_INITDB_ROOT_PASSWORD" --authenticationDatabase admin "$MONGO_DB" --quiet /tmp/explain.js'
```
 
Les résultats obtenus avant les index sont les suivants.
 
| Pipeline | Parcours | Documents examinés | Clés examinées | Temps |
| --- | --- | ---: | ---: | ---: |
| Films ayant reçu le plus de notes | `COLLSCAN` | 100 836 | 0 | 159 ms |
| Genres préférés de l'utilisateur 1 | `COLLSCAN` | 100 836 | 0 | 422 ms |
| Films du genre Comedy | `COLLSCAN` | 100 836 | 0 | 3 404 ms |
 
![Résultat de explain avant les index](rapport/captures/explain-avant.png)
 
Deux index sont ensuite créés avec le script `rapport/indexes.js`.
 
```bash
docker cp rapport/indexes.js movielens-mongo:/tmp/indexes.js
 
docker exec movielens-mongo sh -c 'mongosh -u "$MONGO_INITDB_ROOT_USERNAME" -p "$MONGO_INITDB_ROOT_PASSWORD" --authenticationDatabase admin "$MONGO_DB" --quiet /tmp/indexes.js'
```
 
L'index `movieId_1` de la collection `movies` accélère les `$lookup` et empêche la création de deux films avec le même `movieId`.
 
L'index `userId_1` de la collection `ratings` accélère le `$match` utilisé pour chercher les genres préférés d'un utilisateur.
 
Le même script `rapport/explain.js` est exécuté une seconde fois. Les résultats obtenus après les index sont les suivants.
 
| Pipeline | Parcours | Documents examinés | Clés examinées | Temps |
| --- | --- | ---: | ---: | ---: |
| Films ayant reçu le plus de notes | `COLLSCAN` | 100 836 | 0 | 74 ms |
| Genres préférés de l'utilisateur 1 | `IXSCAN` | 232 | 232 | 4 ms |
| Films du genre Comedy | `COLLSCAN` | 100 836 | 0 | 91 ms |
 
![Résultat de explain après les index](rapport/captures/explain-apres.png)
 
La deuxième requête profite directement de `userId_1`. Elle examine seulement les 232 notes de l'utilisateur 1 au lieu des 100 836 notes de la collection.
 
Les première et troisième requêtes gardent un `COLLSCAN`, car leur `$group` doit lire toutes les notes. Leur `$lookup` utilise maintenant `movieId_1` pour retrouver les films plus rapidement.
 
Le temps peut changer légèrement entre deux exécutions. Les nombres de documents et de clés examinés permettent de vérifier plus précisément l'utilisation des index.
 
## Sécurité

MongoDB utilise un compte administrateur et un compte applicatif limité à la base `movielens`. Les mots de passe sont placés dans `.env`, qui est ignoré par Git. Le fichier `.env.example` contient seulement des valeurs d'exemple.

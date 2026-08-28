import os

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from pymongo import MongoClient


mongo_uri = os.getenv("MONGO_URI")
database_name = os.getenv("MONGO_DB", "movielens")

client = MongoClient(mongo_uri)
database = client[database_name]
movies_collection = database["movies"]
ratings_collection = database["ratings"]

app = FastAPI(title="Projet final NoSQL")


class MovieCreate(BaseModel):
    movieId: int
    title: str
    genres: list[str]


class MovieUpdate(BaseModel):
    title: str | None = None
    genres: list[str] | None = None


@app.get("/health")
def health():
    database.command("ping")
    return {"status": "ok", "database": database_name}


@app.get("/movies")
def list_movies(limit: int = 20):
    limit = min(max(limit, 1), 100)
    movies = movies_collection.find({}, {"_id": 0}).sort("movieId", 1).limit(limit)
    return list(movies)


@app.get("/movies/{movie_id}")
def get_movie(movie_id: int):
    movie = movies_collection.find_one({"movieId": movie_id}, {"_id": 0})

    if movie is None:
        raise HTTPException(status_code=404, detail="Film introuvable")

    return movie


@app.post("/movies", status_code=201)
def create_movie(movie: MovieCreate):
    if movies_collection.find_one({"movieId": movie.movieId}) is not None:
        raise HTTPException(status_code=409, detail="Ce movieId existe deja")

    movie_document = movie.model_dump()
    movies_collection.insert_one(movie_document)

    movie_document.pop("_id", None)
    return movie_document


@app.put("/movies/{movie_id}")
def update_movie(movie_id: int, movie: MovieUpdate):
    fields_to_update = movie.model_dump(exclude_none=True)

    if not fields_to_update:
        raise HTTPException(status_code=400, detail="Aucun champ a modifier")

    result = movies_collection.update_one(
        {"movieId": movie_id},
        {"$set": fields_to_update}
    )

    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Film introuvable")

    return movies_collection.find_one({"movieId": movie_id}, {"_id": 0})


@app.delete("/movies/{movie_id}")
def delete_movie(movie_id: int):
    result = movies_collection.delete_one({"movieId": movie_id})

    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Film introuvable")

    return {"message": "Film supprime"}


@app.get("/agg/most-rated")
def most_rated_movies():
    pipeline = [
        {
            "$group": {
                "_id": "$movieId",
                "numberOfRatings": {"$sum": 1}
            }
        },
        {"$sort": {"numberOfRatings": -1, "_id": 1}},
        {"$limit": 10},
        {
            "$lookup": {
                "from": "movies",
                "localField": "_id",
                "foreignField": "movieId",
                "as": "movie"
            }
        },
        {"$unwind": "$movie"},
        {
            "$project": {
                "_id": 0,
                "movieId": "$_id",
                "title": "$movie.title",
                "genres": "$movie.genres",
                "numberOfRatings": 1
            }
        }
    ]

    return list(ratings_collection.aggregate(pipeline))


@app.get("/agg/users/{user_id}/favorite-genres")
def favorite_genres(user_id: int):
    pipeline = [
        {"$match": {"userId": user_id}},
        {
            "$lookup": {
                "from": "movies",
                "localField": "movieId",
                "foreignField": "movieId",
                "as": "movie"
            }
        },
        {"$unwind": "$movie"},
        {"$unwind": "$movie.genres"},
        {
            "$group": {
                "_id": "$movie.genres",
                "averageRating": {"$avg": "$rating"},
                "numberOfRatings": {"$sum": 1}
            }
        },
        {"$sort": {"averageRating": -1, "numberOfRatings": -1, "_id": 1}},
        {
            "$project": {
                "_id": 0,
                "genre": "$_id",
                "averageRating": {"$round": ["$averageRating", 2]},
                "numberOfRatings": 1
            }
        }
    ]

    return list(ratings_collection.aggregate(pipeline))


@app.get("/agg/top-by-genre/{genre}")
def top_movies_by_genre(genre: str):
    pipeline = [
        {
            "$group": {
                "_id": "$movieId",
                "averageRating": {"$avg": "$rating"},
                "numberOfRatings": {"$sum": 1}
            }
        },
        {"$match": {"numberOfRatings": {"$gte": 20}}},
        {
            "$lookup": {
                "from": "movies",
                "localField": "_id",
                "foreignField": "movieId",
                "as": "movie"
            }
        },
        {"$unwind": "$movie"},
        {"$match": {"movie.genres": genre}},
        {"$sort": {"averageRating": -1, "numberOfRatings": -1, "_id": 1}},
        {"$limit": 10},
        {
            "$project": {
                "_id": 0,
                "movieId": "$_id",
                "title": "$movie.title",
                "genre": genre,
                "averageRating": {"$round": ["$averageRating", 2]},
                "numberOfRatings": 1
            }
        }
    ]

    return list(ratings_collection.aggregate(pipeline))

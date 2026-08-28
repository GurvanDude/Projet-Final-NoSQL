import os

from fastapi import FastAPI
from pymongo import MongoClient


mongo_uri = os.getenv("MONGO_URI")
database_name = os.getenv("MONGO_DB", "movielens")

client = MongoClient(mongo_uri)
database = client[database_name]

app = FastAPI(title="Projet final NoSQL")


@app.get("/health")
def health():
    database.command("ping")
    return {"status": "ok", "database": database_name}

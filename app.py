from fastapi import FastAPI
import json

app = FastAPI()

@app.get("/")
def introduction():
    return {"message": "Hello from FastAPI!"}

def read_database():
    with open("db.json", "r") as file:
        return json.load(file)

def save_database(data):
    with open("db.json", "w") as file:
        json.dump(data, file, indent=4)


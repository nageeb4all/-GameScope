from fastapi import FastAPI

import json

import requests

from fastapi.responses import FileResponse

app = FastAPI()


@app.get("/")
def home():
    return FileResponse("templates/index.html")

@app.get("/test")
def test():
    result = search_game("minecraft")
    return result

@app.get("/history")
def history():
    return read_database()


@app.post("/search")
def search():
    return {
        "message": "Search endpoint works"
    }



def read_database():
    with open("db.json", "r", encoding="utf-8") as file:
        return json.load(file)


def save_database(data):
    with open("db.json", "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)



def search_game(name):

    url = "https://api.rawg.io/api/games"

    params = {
        "key": "033b1009b7fa4f338cda9064f5922054",
        "search": name
    }

    response = requests.get(url, params=params)

    if response.status_code == 200:
        return response.json()

    return None
from fastapi import FastAPI, Form

import json

import requests

from fastapi.responses import FileResponse, RedirectResponse

app = FastAPI()

def search_game(name):

    url = "https://api.rawg.io/api/games"

    params = {
        "key": "033b1009b7fa4f338cda9064f5922054",
        "search": name
    }

    response = requests.get(url, params=params)

    if response.status_code == 200:

        data = response.json()

        games = data.get("results", [])

        if games:

            game = games[0]

            return {
                "name": game["name"],
                "rating": game["rating"],
                "released": game["released"],
                "image": game["background_image"],
                "id": game["id"]
            }

        return {
            "error": "Game not found"
        }

    return {
        "error": "API request failed"
    }

def read_database():
    with open("db.json", "r", encoding="utf-8") as file:
        return json.load(file)

def save_database(data):
    with open("db.json", "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

@app.get("/")
def home():
    return FileResponse("templates/index.html")

@app.get("/already_saved")
def error_saved():
    return FileResponse("templates/already_saved.html")

@app.get("/test")
def test():
    result = search_game("minecraft")
    return result

@app.get("/history")
def history():
    return FileResponse("templates/history.html")


@app.get("/saved_games")
def saved_games():
    return read_database()

last_game = None

@app.get("/results")
def results():
    return FileResponse("templates/results.html")


@app.get("/last_game")
def get_last_game():
    return last_game

@app.post("/search")
def search(game_name: str = Form(...)):
    global last_game

    last_game = search_game(game_name)

    return RedirectResponse(url="/results", status_code=303)

@app.post("/save")
def save_game(game_name: str = Form(...)):

    game = search_game(game_name)

    if "error" in game:
        return game

    database = read_database()

    for saved_game in database:
        if saved_game["name"] == game["name"]:
            return RedirectResponse(url="/already_saved", status_code=303)

    database.append(game)

    save_database(database)

    return RedirectResponse(url="/history", status_code=303)
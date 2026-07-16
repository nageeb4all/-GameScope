from fastapi import FastAPI, Form

import random

def random_game():
    url = "https://api.rawg.io/api/games"

    params = {
        "key": "033b1009b7fa4f338cda9064f5922054",
        "page_size": 40,
        "ordering": "-metacritic",
        "page": random.randint(1, 30)
    }

    response = requests.get(url, params=params)

    if response.status_code != 200:
        return {"error": "API request failed"}

    games = response.json()["results"]
    game = random.choice(games)

    return {
        "id": game["id"],
        "name": game["name"],
        "rating": game["rating"],
        "metacritic": game.get("metacritic", "N/A"),
        "released": game.get("released", "Unknown"),
        "image": game.get("background_image"),
        "platforms": game.get("platforms", [])
    }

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
                "id": game["id"],
                "name": game["name"],
                "rating": game["rating"],
                "metacritic": game.get("metacritic", "N/A"),
                "released": game.get("released", "Unknown"),
                "image": game.get("background_image"),
                "platforms": game.get("platforms", [])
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

@app.post("/delete")
def delete_game(game_id: int = Form(...)):

    database = read_database()

    database = [game for game in database if game["id"] != game_id]

    save_database(database)

    return RedirectResponse(url="/history", status_code=303)

@app.get("/confirm_delete")
def confirm_delete():
    return FileResponse("templates/confirm_delete.html")

@app.get("/")
def home():
    return FileResponse("templates/index.html")

@app.get("/random")
def get_random_game():
    global last_game

    last_game = random_game()

    return RedirectResponse("/results", status_code=303)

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

def get_game_details(game_id):

    url = f"https://api.rawg.io/api/games/{game_id}"

    params = {
        "key": "033b1009b7fa4f338cda9064f5922054"
    }

    response = requests.get(url, params=params)

    if response.status_code == 200:
        return response.json()

    return {"error": "Game not found"}

details = None

@app.get("/details")
def get_details():
    return details

@app.get("/game/{game_id}")
def game(game_id:int):

    global game_details
    global game_screenshots

    game_details = get_game_details(game_id)

    game_screenshots = get_screenshots(game_id)

    return FileResponse("templates/game.html")

@app.get("/screenshots")
def screenshots():
    return game_screenshots

def get_screenshots(game_id):

    url = f"https://api.rawg.io/api/games/{game_id}/screenshots"

    params = {
        "key": "033b1009b7fa4f338cda9064f5922054"
    }

    response = requests.get(url, params=params)

    if response.status_code == 200:
        return response.json()["results"]

    return []

@app.get("/game_details")
def details():
    return game_details

@app.get("/saved_games")
def saved_games():
    return read_database()

last_game = None

game_details = None

game_screenshots = []

@app.get("/results")
def results():
    return FileResponse("templates/results.html")


@app.get("/last_game")
def get_last_game():
    return last_game

@app.post("/search")
def search(game_name: str = Form(...)):
    global last_game

    result = search_game(game_name)

    if "error" in result:
        return RedirectResponse(url="/game_not_found", status_code=303)

    last_game = result

    return RedirectResponse(url="/results", status_code=303)

@app.get("/game_not_found")
def game_not_found():
    return FileResponse("templates/game_not_found.html")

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
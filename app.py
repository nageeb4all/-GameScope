from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def introduction():
    return {"message": "Hello from FastAPI!"}
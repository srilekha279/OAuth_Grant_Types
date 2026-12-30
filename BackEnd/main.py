from fastapi import FastAPI

app = FastAPI(title="FastAPI OAuth Practice")

@app.get("/")
def home():
    return {
        "message": "OAuth Practice Backend is running!"
    }

@app.get("/user")
def get_user():
    return {
        "id": 9,
        "name": "lekha",
        "email": "lekha@gmail.com"
    }
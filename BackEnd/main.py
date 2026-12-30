# from fastapi import FastAPI, Header, HTTPException
from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

app = FastAPI()
security = HTTPBearer(auto_error=False)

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

@app.get("/orders")
def get_orders(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Authorization header missing"
        )

    token = credentials.credentials

    print("Token received:", token)

    return {
        "message": "Orders retrieved successfully",
        "orders": [
            {"id": 1, "product": "Laptop"},
            {"id": 2, "product": "Keyboard"}
        ]
    }
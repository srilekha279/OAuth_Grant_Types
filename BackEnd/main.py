import jwt

from jwt import PyJWKClient
from jwt.exceptions import InvalidTokenError, PyJWKClientError

from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500"],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["Authorization"]
)

ISSUER = "http://localhost:8080/realms/oauth-learning"

JWKS_URL = (
    "http://localhost:8080/realms/oauth-learning/"
    "protocol/openid-connect/certs"
)

jwks_client = PyJWKClient(JWKS_URL)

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
            detail="Bearer token missing"
        )

    token = credentials.credentials

    try:
        signing_key = jwks_client.get_signing_key_from_jwt(token)

        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            issuer=ISSUER,
            options={"verify_aud": False}
        )

        print("Token successfully validated!")
        print("Client ID:", payload.get("client_id"))

        return {
            "message": "Orders retrieved successfully",
            # "client": payload.get("client_id"),
            "client": payload.get("client_id") or payload.get("azp"),
            "orders": [
                {"id": 1, "product": "Laptop"},
                {"id": 2, "product": "Keyboard"}
            ]
        }

    except (InvalidTokenError, PyJWKClientError) as error:
        raise HTTPException(
            status_code=401,
            detail=f"Invalid access token: {str(error)}"
        )
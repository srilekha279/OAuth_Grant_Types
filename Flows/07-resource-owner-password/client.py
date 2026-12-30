
import os
import httpx


# Keycloak configuration
KEYCLOAK_URL = "http://localhost:8080"
REALM = "oauth-learning"

CLIENT_ID = "orders-password-legacy"

TOKEN_ENDPOINT = (
    f"{KEYCLOAK_URL}/realms/{REALM}/protocol/openid-connect/token"
)

ORDERS_API_URL = "http://localhost:8000/orders"


# Read credentials from environment variables
CLIENT_SECRET = os.getenv("PASSWORD_FLOW_CLIENT_SECRET")
USERNAME = os.getenv("OAUTH_TEST_USERNAME")
PASSWORD = os.getenv("OAUTH_TEST_PASSWORD")


if not all([CLIENT_SECRET, USERNAME, PASSWORD]):
    raise ValueError(
        "Set PASSWORD_FLOW_CLIENT_SECRET, "
        "OAUTH_TEST_USERNAME and OAUTH_TEST_PASSWORD."
    )


# Step 1: Request access token using Resource Owner Password Grant
print("Requesting access token using ROPC...")

token_response = httpx.post(
    TOKEN_ENDPOINT,
    data={
        "grant_type": "password",
        "client_id": CLIENT_ID,
        "username": USERNAME,
        "password": PASSWORD,
        "scope": "openid profile email"
    },
    auth=(CLIENT_ID, CLIENT_SECRET)
)


if token_response.status_code != 200:
    print("Token request failed:")
    print(token_response.status_code)
    print(token_response.text)
    raise Exception("Could not obtain access token.")


tokens = token_response.json()

access_token = tokens["access_token"]

print("Access token received successfully.")


# Step 2: Call Orders API
print("Calling Orders API...")

api_response = httpx.get(
    ORDERS_API_URL,
    headers={
        "Authorization": f"Bearer {access_token}"
    }
)

print("Orders API response:")
print(api_response.status_code)
print(api_response.json())
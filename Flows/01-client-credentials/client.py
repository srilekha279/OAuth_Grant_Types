
import os
import httpx

# Keycloak configuration
KEYCLOAK_URL = "http://localhost:8080"
REALM = "oauth-learning"

CLIENT_ID = "adobe-backend"
CLIENT_SECRET = os.getenv("KEYCLOAK_CLIENT_SECRET")

# Orders API
ORDERS_API_URL = "http://localhost:8000/orders"


def get_access_token():
    if not CLIENT_SECRET:
        raise RuntimeError(
            "Set the KEYCLOAK_CLIENT_SECRET environment variable first."
        )

    token_url = (
        f"{KEYCLOAK_URL}/realms/{REALM}"
        "/protocol/openid-connect/token"
    )

    response = httpx.post(
        token_url,
        data={"grant_type": "client_credentials"},
        auth=(CLIENT_ID, CLIENT_SECRET),
        timeout=10
    )

    response.raise_for_status()
    return response.json()["access_token"]


def call_orders_api(access_token):
    response = httpx.get(
        ORDERS_API_URL,
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=10
    )

    response.raise_for_status()
    return response.json()


if __name__ == "__main__":
    try:
        print("Requesting access token from Keycloak...")
        token = get_access_token()
        print("Access token received successfully.")

        print("\nCalling Orders API...")
        orders = call_orders_api(token)

        print("\nOrders API response:")
        print(orders)

    except httpx.HTTPStatusError as error:
        print("HTTP error:", error.response.status_code)
        print(error.response.text)

    except httpx.RequestError as error:
        print("Connection error:", error)

    except RuntimeError as error:
        print(error)

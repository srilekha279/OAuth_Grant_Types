
import os
import secrets
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlencode, urlparse, parse_qs

import httpx


KEYCLOAK_URL = "http://localhost:8080"
REALM = "oauth-learning"

CLIENT_ID = "orders-web"
CLIENT_SECRET = os.getenv("ORDERS_WEB_CLIENT_SECRET")

REDIRECT_URI = "http://127.0.0.1:5002/callback"

AUTHORIZATION_ENDPOINT = (
    f"{KEYCLOAK_URL}/realms/{REALM}/protocol/openid-connect/auth"
)

TOKEN_ENDPOINT = (
    f"{KEYCLOAK_URL}/realms/{REALM}/protocol/openid-connect/token"
)

ORDERS_API_URL = "http://localhost:8000/orders"

authorization_result = {}


class CallbackHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        parsed_url = urlparse(self.path)

        if parsed_url.path != "/callback":
            self.send_error(404)
            return

        query = parse_qs(parsed_url.query)

        authorization_result["code"] = query.get("code", [None])[0]
        authorization_result["state"] = query.get("state", [None])[0]
        authorization_result["error"] = query.get("error", [None])[0]

        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()

        self.wfile.write(
            b"<h2>Login completed.</h2>"
            b"<p>You can close this browser tab.</p>"
        )

    def log_message(self, format, *args):
        pass


def get_authorization_code():
    state = secrets.token_urlsafe(32)

    params = {
        "client_id": CLIENT_ID,
        "response_type": "code",
        "redirect_uri": REDIRECT_URI,
        "scope": "openid profile email",
        "state": state
    }

    authorization_url = (
        f"{AUTHORIZATION_ENDPOINT}?{urlencode(params)}"
    )

    server = HTTPServer(("127.0.0.1", 5002), CallbackHandler)
    server.timeout = 180

    print("Opening Keycloak login...")
    webbrowser.open(authorization_url)

    print("Waiting for authorization response...")

    try:
        server.handle_request()
    finally:
        server.server_close()

    if authorization_result.get("error"):
        raise RuntimeError(
            f"Authorization failed: {authorization_result['error']}"
        )

    if authorization_result.get("state") != state:
        raise RuntimeError("Invalid state.")

    code = authorization_result.get("code")

    if not code:
        raise RuntimeError("Authorization code not received.")

    return code


def exchange_code_for_tokens(code):
    response = httpx.post(
        TOKEN_ENDPOINT,
        data={
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": REDIRECT_URI
        },
        auth=(CLIENT_ID, CLIENT_SECRET),
        timeout=10
    )

    response.raise_for_status()
    return response.json()


def refresh_access_token(refresh_token):
    response = httpx.post(
        TOKEN_ENDPOINT,
        data={
            "grant_type": "refresh_token",
            "refresh_token": refresh_token
        },
        auth=(CLIENT_ID, CLIENT_SECRET),
        timeout=10
    )

    response.raise_for_status()
    return response.json()


def call_orders_api(access_token):
    response = httpx.get(
        ORDERS_API_URL,
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=10
    )

    response.raise_for_status()
    return response.json()


if __name__ == "__main__":

    if not CLIENT_SECRET:
        raise RuntimeError(
            "Set the ORDERS_WEB_CLIENT_SECRET environment variable first."
        )

    try:
        print("Starting Authorization Code flow...")

        code = get_authorization_code()

        print("Exchanging authorization code for tokens...")
        initial_tokens = exchange_code_for_tokens(code)

        refresh_token = initial_tokens["refresh_token"]

        print("Initial access token received.")
        print("Refresh token received.")

        print("\nRequesting a new access token using refresh token...")

        refreshed_tokens = refresh_access_token(refresh_token)

        new_access_token = refreshed_tokens["access_token"]

        print("New access token received successfully.")

        print("\nCalling Orders API with the new access token...")

        orders = call_orders_api(new_access_token)

        print("\nOrders API response:")
        print(orders)

    except httpx.HTTPStatusError as error:
        print("HTTP error:", error.response.status_code)
        print(error.response.text)

    except httpx.RequestError as error:
        print("Connection error:", error)

    except RuntimeError as error:
        print("Error:", error)


import os
import secrets
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlencode, urlparse, parse_qs

import httpx


# Keycloak configuration
KEYCLOAK_URL = "http://localhost:8080"
REALM = "oauth-learning"

CLIENT_ID = "orders-web"
CLIENT_SECRET = os.getenv("ORDERS_WEB_CLIENT_SECRET")

REDIRECT_URI = "http://127.0.0.1:5000/callback"

AUTHORIZATION_ENDPOINT = (
    f"{KEYCLOAK_URL}/realms/{REALM}/protocol/openid-connect/auth"
)

TOKEN_ENDPOINT = (
    f"{KEYCLOAK_URL}/realms/{REALM}/protocol/openid-connect/token"
)

ORDERS_API_URL = "http://localhost:8000/orders"


# Values received by our local callback server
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
            b"<h2>Authorization response received.</h2>"
            b"<p>You can close this browser tab and return to Python.</p>"
        )

    def log_message(self, format, *args):
        # Avoid unnecessary HTTP server logs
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

    authorization_url = f"{AUTHORIZATION_ENDPOINT}?{urlencode(params)}"

    server = HTTPServer(("127.0.0.1", 5000), CallbackHandler)
    server.timeout = 180

    print("Opening Keycloak login in your browser...")
    webbrowser.open(authorization_url)

    print("Waiting for the authorization response...")

    try:
        server.handle_request()
    finally:
        server.server_close()

    if authorization_result.get("error"):
        raise RuntimeError(
            f"Authorization failed: {authorization_result['error']}"
        )

    if authorization_result.get("state") != state:
        raise RuntimeError("Invalid state. Possible CSRF attack.")

    code = authorization_result.get("code")

    if not code:
        raise RuntimeError("Authorization code was not received.")

    print("Authorization code received successfully.")
    return code


def exchange_code_for_token(code):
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

    if not CLIENT_SECRET:
        raise RuntimeError(
            "Set the ORDERS_WEB_CLIENT_SECRET environment variable first."
        )

    try:
        code = get_authorization_code()

        print("\nExchanging authorization code for access token...")
        access_token = exchange_code_for_token(code)
        print("Access token received successfully.")

        print("\nCalling Orders API...")
        orders = call_orders_api(access_token)

        print("\nOrders API response:")
        print(orders)

    except httpx.HTTPStatusError as error:
        print("HTTP error:", error.response.status_code)
        print(error.response.text)

    except httpx.RequestError as error:
        print("Connection error:", error)

    except RuntimeError as error:
        print("Error:", error)


import hashlib
import secrets
import base64
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlencode, urlparse, parse_qs

import httpx


# Keycloak configuration
KEYCLOAK_URL = "http://localhost:8080"
REALM = "oauth-learning"
CLIENT_ID = "orders-spa"

REDIRECT_URI = "http://127.0.0.1:5001/callback"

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
            b"<h2>Authorization response received.</h2>"
            b"<p>You can close this tab and return to Python.</p>"
        )

    def log_message(self, format, *args):
        pass


def generate_pkce_pair():
    # Generate a cryptographically random code verifier
    code_verifier = secrets.token_urlsafe(64)

    # Create SHA-256 hash of the verifier
    challenge_bytes = hashlib.sha256(
        code_verifier.encode("ascii")
    ).digest()

    # Convert hash to Base64 URL-safe format
    code_challenge = base64.urlsafe_b64encode(
        challenge_bytes
    ).decode("ascii").rstrip("=")

    return code_verifier, code_challenge


def get_authorization_code(code_challenge):
    state = secrets.token_urlsafe(32)

    params = {
        "client_id": CLIENT_ID,
        "response_type": "code",
        "redirect_uri": REDIRECT_URI,
        "scope": "openid profile email",
        "state": state,
        "code_challenge": code_challenge,
        "code_challenge_method": "S256"
    }

    authorization_url = (
        f"{AUTHORIZATION_ENDPOINT}?{urlencode(params)}"
    )

    server = HTTPServer(("127.0.0.1", 5001), CallbackHandler)
    server.timeout = 180

    print("Opening Keycloak login in your browser...")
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
        raise RuntimeError("Invalid state. Possible CSRF attack.")

    code = authorization_result.get("code")

    if not code:
        raise RuntimeError("Authorization code was not received.")

    print("Authorization code received successfully.")
    return code


def exchange_code_for_token(code, code_verifier):
    response = httpx.post(
        TOKEN_ENDPOINT,
        data={
            "grant_type": "authorization_code",
            "client_id": CLIENT_ID,
            "code": code,
            "redirect_uri": REDIRECT_URI,
            "code_verifier": code_verifier
        },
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
        print("Generating PKCE code verifier and challenge...")
        code_verifier, code_challenge = generate_pkce_pair()

        print("PKCE values generated.")

        code = get_authorization_code(code_challenge)

        print("\nExchanging authorization code using PKCE verifier...")
        access_token = exchange_code_for_token(
            code,
            code_verifier
        )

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

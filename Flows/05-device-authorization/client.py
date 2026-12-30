
import time
import httpx


# Keycloak configuration
KEYCLOAK_URL = "http://localhost:8080"
REALM = "oauth-learning"

CLIENT_ID = "orders-device"

DEVICE_AUTHORIZATION_ENDPOINT = (
    f"{KEYCLOAK_URL}/realms/{REALM}"
    "/protocol/openid-connect/auth/device"
)

TOKEN_ENDPOINT = (
    f"{KEYCLOAK_URL}/realms/{REALM}"
    "/protocol/openid-connect/token"
)

ORDERS_API_URL = "http://localhost:8000/orders"


def request_device_code():
    response = httpx.post(
        DEVICE_AUTHORIZATION_ENDPOINT,
        data={
            "client_id": CLIENT_ID,
            "scope": "openid profile email"
        },
        timeout=10
    )

    response.raise_for_status()
    return response.json()


def poll_for_access_token(device_code, interval, expires_in):
    start_time = time.time()

    while time.time() - start_time < expires_in:

        response = httpx.post(
            TOKEN_ENDPOINT,
            data={
                "grant_type": (
                    "urn:ietf:params:oauth:grant-type:device_code"
                ),
                "client_id": CLIENT_ID,
                "device_code": device_code
            },
            timeout=10
        )

        result = response.json()

        if response.is_success:
            return result

        error = result.get("error")

        if error == "authorization_pending":
            print("Waiting for user authorization...")
            time.sleep(interval)

        elif error == "slow_down":
            interval += 5
            print("Polling too frequently. Increasing interval...")
            time.sleep(interval)

        elif error == "access_denied":
            raise RuntimeError("User denied the authorization request.")

        elif error == "expired_token":
            raise RuntimeError("Device code has expired.")

        else:
            raise RuntimeError(
                f"Token request failed: {result}"
            )

    raise RuntimeError("Device authorization timed out.")


def call_orders_api(access_token):
    response = httpx.get(
        ORDERS_API_URL,
        headers={
            "Authorization": f"Bearer {access_token}"
        },
        timeout=10
    )

    response.raise_for_status()
    return response.json()


if __name__ == "__main__":

    try:
        print("Requesting device code from Keycloak...")

        device_response = request_device_code()

        device_code = device_response["device_code"]
        user_code = device_response["user_code"]

        verification_uri = (
            device_response.get("verification_uri_complete")
            or device_response["verification_uri"]
        )

        interval = device_response.get("interval", 5)
        expires_in = device_response["expires_in"]

        print("\nDevice authorization details:")
        print("Verification URL:", verification_uri)
        print("User code:", user_code)
        print(f"Code expires in {expires_in} seconds.")

        print("\nOpen the verification URL in your browser.")
        print("Enter the user code if requested.")
        print("Complete login and approve the request.")

        print("\nWaiting for authorization...")

        tokens = poll_for_access_token(
            device_code,
            interval,
            expires_in
        )

        access_token = tokens["access_token"]

        print("\nAccess token received successfully.")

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

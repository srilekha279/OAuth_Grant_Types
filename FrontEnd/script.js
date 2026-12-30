
const KEYCLOAK_URL = "http://localhost:8080";
const REALM = "oauth-learning";

const CLIENT_ID = "orders-implicit";

const REDIRECT_URI =
    "http://127.0.0.1:5500/index.html";

const AUTHORIZATION_ENDPOINT =
    `${KEYCLOAK_URL}/realms/${REALM}/protocol/openid-connect/auth`;

const ORDERS_API_URL =
    "http://localhost:8000/orders";

let accessToken = null;

const loginButton = document.getElementById("loginButton");
const ordersButton = document.getElementById("ordersButton");
const logoutButton = document.getElementById("logoutButton");

const statusElement = document.getElementById("status");
const ordersElement = document.getElementById("orders");


function login() {

    // Generate a random state value
    const state = crypto.randomUUID();

    // Store state temporarily to validate the redirect
    sessionStorage.setItem("oauth_state", state);

    const params = new URLSearchParams({
        client_id: CLIENT_ID,
        response_type: "token",
        redirect_uri: REDIRECT_URI,
        scope: "profile email",
        state: state
    });

    const authorizationUrl =
        `${AUTHORIZATION_ENDPOINT}?${params.toString()}`;

    // Redirect browser to Keycloak
    window.location.href = authorizationUrl;
}


function handleAuthorizationResponse() {

    // Implicit Grant returns the token in the URL fragment
    const fragment = window.location.hash;

    if (!fragment) {
        return;
    }

    const params = new URLSearchParams(
        fragment.substring(1)
    );

    const returnedState = params.get("state");
    const expectedState = sessionStorage.getItem("oauth_state");

    if (!expectedState || returnedState !== expectedState) {
        statusElement.textContent = "Invalid state. Login rejected.";
        return;
    }

    const error = params.get("error");

    if (error) {
        statusElement.textContent =
            `Login failed: ${error}`;
        return;
    }

    // Extract access token directly from URL fragment
    accessToken = params.get("access_token");

    if (!accessToken) {
        statusElement.textContent =
            "Access token not found.";
        return;
    }

    sessionStorage.removeItem("oauth_state");

    statusElement.textContent =
        "Successfully authenticated with Keycloak!";

    ordersButton.disabled = false;
    logoutButton.disabled = false;

    console.log("Access token received!");
    console.log("Token type:", params.get("token_type"));
    console.log("Expires in:", params.get("expires_in"));

    // Keep the URL fragment visible for this learning exercise.
}


async function getOrders() {

    if (!accessToken) {
        statusElement.textContent =
            "Please login first.";
        return;
    }

    try {

        const response = await fetch(ORDERS_API_URL, {
            method: "GET",
            headers: {
                "Authorization": `Bearer ${accessToken}`
            }
        });

        const result = await response.json();

        console.log("Orders API status:", response.status);
        console.log("Orders API response:", result);

        if (!response.ok) {
            throw new Error(result.detail || "API request failed");
        }

        ordersElement.textContent =
            JSON.stringify(result, null, 2);

    } catch (error) {

        console.error("API error:", error);

        ordersElement.textContent = error.message;
    }
}


function logout() {

    accessToken = null;

    ordersButton.disabled = true;
    logoutButton.disabled = true;

    ordersElement.textContent = "";

    statusElement.textContent = "Session cleared.";

    // Remove token from URL
    window.history.replaceState(
        {},
        document.title,
        window.location.pathname
    );
}


loginButton.addEventListener("click", login);
ordersButton.addEventListener("click", getOrders);
logoutButton.addEventListener("click", logout);

// Check whether Keycloak redirected back with a token
handleAuthorizationResponse();

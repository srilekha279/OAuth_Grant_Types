
# 2. Authorization Code Flow

## 2.1 Objective

Understand how a web application authenticates a user through an Identity Provider and receives an authorization code, which is exchanged for an access token.

### Scenario

A user wants to access the Orders Web Application.

Instead of collecting the user's password, the application redirects the user to Keycloak for authentication.

## 2.2 Keycloak User Configuration

We need a normal user account to test user authentication.

### Create User

1. Open the Keycloak Admin Console: `http://localhost:8080`.
2. Select the `oauth-learning` realm.
3. Navigate to **Users**.
4. Click **Create new user**.

Configure:

| Setting | Value |
|---|---|
| Username | `srilekha-oauth` |
| Email | User's email address |
| First name | Sri |
| Last name | Lekha |
| Email verified | OFF |
| Enabled | ON |

5. Click Create.
6. Open the newly created user.
7. Navigate to **Credentials**.
8. Click **Set password**.
9. Enter a password.
10. Set **Temporary** to OFF.
11. Save the password.

This user account is used to log in through the Keycloak login page.

## 2.3 Create Client: orders-web

Navigate to:

`Clients → Create client`

### General settings

| Setting | Value |
|---|---|
| Client type | OpenID Connect |
| Client ID | `orders-web` |
| Name | `Orders Web Application` |
| Description | Confidential web client for learning OAuth 2.0 Authorization Code flow |

### Capability config

| Setting | Value |
|---|---|
| Client authentication | ON |
| Authorization | OFF |
| Standard flow | ON |
| Direct access grants | OFF |
| Implicit flow | OFF |
| Service accounts roles | OFF |

### Login settings

| Setting | Value |
|---|---|
| Root URL | Leave blank |
| Home URL | Leave blank |
| Valid redirect URIs | `https://oauth.pstmn.io/v1/browser-callback` |
| Valid post logout redirect URIs | Leave blank |
| Web origins | Leave blank |

The redirect URI is Postman's callback URL. Keycloak redirects the browser to this URL after successful authentication.

### Client Secret

1. Open the `orders-web` client.
2. Navigate to the **Credentials** tab.
3. Copy the generated Client Secret.
4. Use this secret in Postman.

Never commit the client secret to Git.

## 2.4 Postman Configuration

Create or open a request and navigate to:

`Authorization → OAuth 2.0`

Configure:

| Setting | Value |
|---|---|
| Grant Type | Authorization Code |
| Callback URL | `https://oauth.pstmn.io/v1/browser-callback` |
| Auth URL | `http://localhost:8080/realms/oauth-learning/protocol/openid-connect/auth` |
| Access Token URL | `http://localhost:8080/realms/oauth-learning/protocol/openid-connect/token` |
| Client ID | `orders-web` |
| Client Secret | Secret generated for `orders-web` |
| Scope | `openid profile email` |
| Client Authentication | Send as Basic Auth header |

## 2.5 Execution Steps

1. Click **Get New Access Token** in Postman.
2. Postman opens the Keycloak authorization page in the browser.
3. Enter the username and password of the user created in the `oauth-learning` realm.
4. Complete any required profile update.
5. Keycloak redirects the browser to Postman's callback URL with an authorization code.
6. Postman exchanges the authorization code for an access token.
7. Keycloak returns the access token.
8. Select **Use Token** in Postman.

## 2.6 Authorization Code Flow - How It Works

1. The application redirects the browser to Keycloak's authorization endpoint.
2. The user authenticates with Keycloak.
3. Keycloak returns an authorization code through the registered redirect URI.
4. The client exchanges the authorization code at the token endpoint.
5. Keycloak validates the request and returns an access token.

## 2.7 JWT Observations

The access token contained the following claims:

| Claim | Meaning |
|---|---|
| `sub` | Logged-in user's unique identifier |
| `azp` | Client application (`orders-web`) |
| `preferred_username` | Authenticated username |
| `name` | User's display name |
| `email` | User's email |
| `auth_time` | Time when the user authenticated |
| `sid` | Keycloak login session identifier |
| `scope` | `openid email profile` |
| `aud` | `account` |

### Important Observations

- Unlike Client Credentials, Authorization Code involves a human user.
- The `sub` claim identifies the logged-in user.
- The `azp` claim identifies the client application.
- User-related claims such as name, username and email are present.
- The authorization code is exchanged for an access token at the token endpoint.

## 2.8 Test Results

| Test | Result |
|---|---|
| Keycloak user authentication | Successful |
| Authorization code received | Successful |
| Authorization code exchanged for access token | Successful |
| Orders API accepted the token | 200 OK |

**Note:** Our Python API currently skips audience validation. The token's audience is `account`, not `orders-api`. Audience validation will be implemented in the .NET API exercise.




## Programmatic Implementation (Python)

### Objective

Implement the OAuth 2.0 Authorization Code flow using a Python web client.

Unlike the Client Credentials flow, this flow involves a user signing in through a browser.

### Keycloak Configuration

Client ID: `orders-web`

Client authentication: ON

Standard flow: ON

Direct access grants: OFF

Valid redirect URI:

`http://127.0.0.1:5000/callback`

The client secret is stored in an environment variable, not in the source code.

### Implementation

File: `client.py`

The Python application performs these steps:

1. Generates a random `state` value.
2. Redirects the browser to Keycloak's authorization endpoint.
3. User authenticates with Keycloak.
4. Keycloak redirects the browser to the Python callback URL with an authorization code.
5. Python validates the returned `state`.
6. Python exchanges the authorization code for an access token.
7. Python calls the Orders API using the Bearer token.

### Run the Application

Set the client secret:

```powershell
$env:ORDERS_WEB_CLIENT_SECRET = "YOUR_CLIENT_SECRET"
```

Run:

```powershell
py .\Flows\02-authorization-code\client.py
```

### Expected Result

The browser opens the Keycloak login page.

After successful authentication, the Python application receives the authorization code, exchanges it for an access token, and calls the Orders API.

Expected API response:

```json
{
  "message": "Orders retrieved successfully",
  "client": "orders-web",
  "orders": [
    {"id": 1, "product": "Laptop"},
    {"id": 2, "product": "Keyboard"}
  ]
}
```

### Security Observations

- The client secret is kept on the backend.
- The authorization code is short-lived and single-use.
- The `state` parameter helps protect against CSRF attacks.
- The redirect URI must match the URI registered in Keycloak.
- The access token is sent to the API using the Bearer authorization scheme.

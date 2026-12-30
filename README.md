
# OAuth 2.0 Grant Types – Hands-on Practice

A practical project to understand and implement different OAuth 2.0 grant types using **Keycloak, Python, FastAPI, and JavaScript**.

The objective is to understand how applications obtain access tokens from an Identity Provider and use those tokens to access protected APIs.

Instead of learning only the theory, this project demonstrates each flow through working implementations.

## 1. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Implement OAuth client applications |
| Keycloak | Identity Provider and Authorization Server |
| FastAPI | Build the protected backend API |
| HTTPX | Send HTTP requests to Keycloak and APIs |
| PyJWT | Validate JWT access tokens |
| JavaScript | Implement browser-based OAuth flow |
| HTML/CSS | Build the frontend |
| Git/GitHub | Version control |

## 2. Project Architecture

This project contains three main components:

- **Keycloak:** Authenticates users and clients and issues access tokens.
- **Python clients / Frontend:** Demonstrate different OAuth grant types and obtain access tokens.
- **Orders API:** A protected FastAPI application that validates access tokens and returns order information.

### High-level flow

```text
                  User / Application
                          |
                          |
                          v
                 OAuth Client Application
                          |
                          |
                 Authorization Request
                          |
                          v
                 +-------------------+
                 |     Keycloak      |
                 |                   |
                 | Identity Provider |
                 | Authorization     |
                 | Server            |
                 +-------------------+
                          |
                          |
                    Access Token
                          |
                          v
                 OAuth Client Application
                          |
                          |
                   Bearer Token
                          |
                          v
                 +-------------------+
                 |    Orders API     |
                 |                   |
                 | FastAPI Backend   |
                 | JWT Validation    |
                 +-------------------+
                          |
                          |
                    Orders Response
```

## 3. Project Structure

```text
OAuth_Grant_Types/
│
├── BackEnd/
│   ├── main.py
│   └── myvenv/
│
├── FrontEnd/
│   ├── index.html
│   ├── script.js
│   └── style.css
│
├── Flows/
│   ├── 01-client-credentials/
│   │   ├── client.py
│   │   ├── inspect_token.py
│   │   └── README.md
│   │
│   ├── 02-authorization-code/
│   │   ├── client.py
│   │   └── README.md
│   │
│   ├── 03-authorization-code-pkce/
│   │   ├── client.py
│   │   └── README.md
│   │
│   ├── 04-refresh-token/
│   │   ├── client.py
│   │   └── README.md
│   │
│   ├── 05-device-authorization/
│   │   ├── client.py
│   │   └── README.md
│   │
│   ├── 06-implicit/
│   │   └── README.md
│   │
│   └── 07-resource-owner-password/
│       ├── client.py
│       └── README.md
│
├── requirements.txt
├── .gitignore
└── README.md
```

**Note:** Flow 6 is implemented using the browser frontend instead of a Python `client.py`.

## 4. Implemented OAuth 2.0 Grant Types

The project demonstrates the following seven flows.

| No. | Grant Type | Implementation |
|---|---|---|
| 01 | Client Credentials | Python |
| 02 | Authorization Code | Python |
| 03 | Authorization Code + PKCE | Python |
| 04 | Refresh Token | Python |
| 05 | Device Authorization | Python |
| 06 | Implicit Grant | HTML + JavaScript |
| 07 | Resource Owner Password Credentials | Python |

### Flow 1 – Client Credentials

Used for machine-to-machine communication when an application needs to access an API without a user logging in.

Example: A backend service calling another backend service.

### Flow 2 – Authorization Code

Used when a user authenticates through an Identity Provider.

The application receives an authorization code and exchanges it for tokens.

### Flow 3 – Authorization Code + PKCE

An enhanced Authorization Code flow that uses a `code_verifier` and `code_challenge`.

PKCE protects the authorization code exchange, particularly for public clients that cannot securely store a client secret.

### Flow 4 – Refresh Token

Used to obtain a new access token without requiring the user to authenticate again, as long as the refresh token remains valid.

### Flow 5 – Device Authorization

Designed for devices that have limited input capabilities or do not provide a convenient browser-based login experience.

Example: Smart TVs and command-line applications.

### Flow 6 – Implicit Grant

An older browser-based OAuth flow in which the access token is returned directly through the URL fragment.

This flow is deprecated for modern applications. Authorization Code + PKCE is recommended instead.

### Flow 7 – Resource Owner Password Credentials

The application directly collects the user's username and password and sends them to the Authorization Server.

This is a legacy grant type and should not be used in new applications.

More implementation details are available in the individual README files inside the `Flows` directory.

## 5. Keycloak Setup

Keycloak is used as the Identity Provider and Authorization Server.

### Start Keycloak

This project uses Keycloak 26.8.4.

Start Keycloak using:

```powershell
cd C:\OAuth-Tools\keycloak-26.8.4
bin\kc.bat start-dev
```

Open the Keycloak administration console:

http://localhost:8080

### Realm Configuration

Create a realm named:

```text
oauth-learning
```

The issuer URL is:

```text
http://localhost:8080/realms/oauth-learning
```

### Clients Created

The following clients are used for the demonstrations:

| Client ID | Purpose |
|---|---|
| `adobe-backend` | Client Credentials |
| `orders-web` | Authorization Code and Refresh Token |
| `orders-spa` | Authorization Code + PKCE |
| `orders-device` | Device Authorization |
| `orders-implicit` | Implicit Grant |
| `orders-password-legacy` | Resource Owner Password |

A test user is also created in the realm for user-based authentication flows.

Each flow has its own README containing the required client settings.

## 6. Backend API Setup

The backend is implemented using FastAPI.

It exposes the following endpoints:

| Endpoint | Purpose |
|---|---|
| `GET /` | Check whether the backend is running |
| `GET /user` | Return sample user information |
| `GET /orders` | Protected endpoint that requires a Bearer token |

### Install dependencies

From the project root, create a virtual environment if you do not already have one:

```powershell
py -m venv BackEnd/myvenv
```

Activate it:

```powershell
.\BackEnd\myvenv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

### Start the backend

From the project root:

```powershell
py -m uvicorn main:app --app-dir BackEnd --reload
```

Backend URL:

```text
http://localhost:8000
```

FastAPI Swagger documentation:

```text
http://localhost:8000/docs
```

## 7. How Access Token Validation Works

The Orders API is a protected resource server.

When a client calls the `/orders` endpoint, it sends the access token in the Authorization header:

```http
GET /orders
Authorization: Bearer <access_token>
```

The backend performs the following operations:

1. Extracts the access token from the Authorization header.
2. Retrieves Keycloak's public signing key using its JWKS endpoint.
3. Validates the JWT signature.
4. Validates the token issuer.
5. Validates the token expiration.
6. Returns the requested orders if validation succeeds.

Keycloak JWKS endpoint:

```text
http://localhost:8080/realms/oauth-learning/protocol/openid-connect/certs
```

Issuer:

```text
http://localhost:8080/realms/oauth-learning
```

**Learning note:** The current practice backend disables audience validation (`verify_aud=False`). Therefore, this implementation does not yet verify that the token was specifically issued for the Orders API. Audience validation should be configured before using this design in production.

## 8. Environment Variables

Client secrets and test user credentials are kept outside the Python source code using environment variables.

### Client Credentials

```powershell
$env:KEYCLOAK_CLIENT_SECRET = "YOUR_CLIENT_SECRET"
```

### Authorization Code and Refresh Token

```powershell
$env:ORDERS_WEB_CLIENT_SECRET = "YOUR_CLIENT_SECRET"
```

### Resource Owner Password

```powershell
$env:PASSWORD_FLOW_CLIENT_SECRET = "YOUR_CLIENT_SECRET"
$env:OAUTH_TEST_USERNAME = "YOUR_TEST_USERNAME"
$env:OAUTH_TEST_PASSWORD = "YOUR_TEST_PASSWORD"
```

Set the variables in the terminal before running the corresponding scripts.

These PowerShell variables are available only in the current terminal session.

**Never commit actual client secrets, passwords, or access tokens to GitHub.**

## 9. Running the Individual Flows

Make sure Keycloak and the backend API are running.

Activate the Python virtual environment from the project root:

```powershell
.\BackEnd\myvenv\Scripts\Activate.ps1
```

Run the required client:

```powershell
py .\Flows\01-client-credentials\client.py
```

Other implementations can be executed similarly:

```powershell
py .\Flows\02-authorization-code\client.py

py .\Flows\03-authorization-code-pkce\client.py

py .\Flows\04-refresh-token\client.py

py .\Flows\05-device-authorization\client.py

py .\Flows\07-resource-owner-password\client.py
```

For Flow 6, start the frontend separately:

```powershell
cd FrontEnd
py -m http.server 5500 --bind 127.0.0.1
```

Open:

```text
http://127.0.0.1:5500/index.html
```

Refer to each flow's README for its specific configuration and execution instructions.

## 10. Security Considerations

This is a learning project and uses a local development environment.

Important security considerations:

- Do not hardcode client secrets in source code.
- Do not expose access tokens or refresh tokens.
- Use HTTPS in production.
- Validate token signature, issuer, expiration and audience.
- Protect refresh tokens and handle token rotation when enabled.
- Use Authorization Code + PKCE for modern public clients.
- Avoid Implicit Grant and Resource Owner Password Credentials in new applications.
- Use appropriate client authentication for confidential clients.
- Keep development-only Keycloak settings out of production.

## 11. Key Learnings

Through this project, I explored:

- How OAuth 2.0 grant types work in practice.
- The difference between public and confidential clients.
- How an Identity Provider authenticates users.
- How applications obtain access tokens.
- How authorization codes are exchanged for tokens.
- How PKCE protects authorization code exchanges.
- How refresh tokens are used to obtain new access tokens.
- How device authorization works.
- How browser-based OAuth authentication can be inspected using Chrome DevTools.
- How JWT access tokens are validated using public signing keys.
- How a backend API protects resources using Bearer token authentication.

## 12. References

- [OAuth 2.0 – RFC 6749](https://datatracker.ietf.org/doc/html/rfc6749)
- [OAuth 2.0 Security Best Current Practice – RFC 9700](https://datatracker.ietf.org/doc/html/rfc9700)
- [OAuth 2.0 for Native Apps – RFC 8252](https://datatracker.ietf.org/doc/html/rfc8252)
- [Proof Key for Code Exchange (PKCE) – RFC 7636](https://datatracker.ietf.org/doc/html/rfc7636)
- [OpenID Connect](https://openid.net/developers/how-connect-works/)
- [Keycloak Documentation](https://www.keycloak.org/documentation)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)

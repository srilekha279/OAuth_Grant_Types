# OAuth 2.0 Grant Types - Hands-on Practice

## Environment

- Identity Provider: Keycloak 26.8.4
- Realm: `oauth-learning`
- Backend API: Python FastAPI
- API Testing: Postman and Swagger UI
- Programming Language: Python

---

# 1. Client Credentials Flow

## Objective

Understand how a backend application obtains an access token from Keycloak without user interaction and uses it to access a protected API.

### Scenario

The Adobe backend application needs to access the Orders API.

There is no user login involved. The backend authenticates itself using its client ID and client secret.

## 1.1 Keycloak Configuration

### Create Realm

1. Open `http://localhost:8080`.
2. Log in to the Keycloak Admin Console.
3. Create a realm named `oauth-learning`.

### Create Client: adobe-backend

Navigate to:

`Clients → Create client`

Configure the following:

| Setting | Value |
|---|---|
| Client type | OpenID Connect |
| Client ID | `adobe-backend` |
| Client authentication | ON |
| Authorization | OFF |
| Standard flow | OFF |
| Direct access grants | OFF |
| Implicit flow | OFF |
| Service accounts roles | ON |

After creating the client:

1. Open the Credentials tab.
2. Copy the generated Client Secret.
3. Keep the secret private. Never commit it to Git.

### Create Client: orders-api

Navigate to:

`Clients → Create client`

Configure the following:

| Setting | Value |
|---|---|
| Client type | OpenID Connect |
| Client ID | `orders-api` |
| Client authentication | OFF |
| Authorization | OFF |
| Standard flow | OFF |
| Direct access grants | OFF |
| Implicit flow | OFF |
| Service accounts roles | OFF |

This client represents our Orders API (resource server).

## 1.2 Request Access Token Using Postman

**Method:** POST

**Token endpoint:**

`http://localhost:8080/realms/oauth-learning/protocol/openid-connect/token`

### Authorization

Select Basic Auth:

- Username: `adobe-backend`
- Password: Client Secret of `adobe-backend`

### Body

Select `x-www-form-urlencoded`.

| Key | Value |
|---|---|
| grant_type | `client_credentials` |

Send the request.

Keycloak returns an access token.

## 1.3 JWT Validation in FastAPI

The Orders API receives the access token through the Authorization header.

The API uses PyJWT and Keycloak's JWKS endpoint to:

1. Retrieve the signing key.
2. Verify the JWT signature.
3. Verify the issuer.
4. Verify the expiration time.

**Issuer:**

`http://localhost:8080/realms/oauth-learning`

**JWKS endpoint:**

`http://localhost:8080/realms/oauth-learning/protocol/openid-connect/certs`

**Note:** Audience validation is temporarily disabled in this Python learning implementation. We will implement audience validation in the .NET API using JWT Bearer middleware.

## 1.4 Test Results

| Test | Expected result | Result |
|---|---|---|
| Request token using Client Credentials | Access token returned | Successful |
| Send valid Keycloak token to Orders API | 200 OK | Successful |
| Send malformed/fake JWT | 401 Unauthorized | Successful |

## 1.5 Important Concepts Learned

- Client Credentials is used for machine-to-machine authentication.
- No human user needs to log in.
- The client secret authenticates the backend application to Keycloak.
- Keycloak signs the JWT using its private key.
- The API verifies the JWT using Keycloak's public signing key.
- A refresh token is generally not issued in this flow.
- The client requests another access token when the current token expires.

---

# 2. Authorization Code Flow

## Objective

Understand how a web application authenticates a user through an Identity Provider and receives an authorization code, which is exchanged for an access token.

### Scenario

A user wants to access the Orders Web Application.

Instead of collecting the user's password, the application redirects the user to Keycloak for authentication.

## 2.1 Keycloak Configuration

### Create Client: orders-web

Navigate to:

`Clients → Create client`

Configure the following:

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
| Valid redirect URIs | `https://oauth.pstmn.io/v1/callback` |
| Valid post logout redirect URIs | Leave blank |
| Web origins | Leave blank |

The redirect URI is Postman's callback URL. Keycloak redirects the browser to this URL after successful authentication.

---
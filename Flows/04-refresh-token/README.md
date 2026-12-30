
## 4. Refresh Token Flow

### Objective

Understand how an application obtains a new access token using a refresh token without asking the user to log in again.

### Client Configuration

Reused the existing `orders-web` confidential client.

The client was configured with:
- Standard Flow enabled.
- Client authentication enabled.
- Direct Access Grants disabled.
- Redirect URI: `https://oauth.pstmn.io/v1/browser-callback`.

### Step 1: Obtain Initial Tokens

Used Authorization Code flow through Postman.

Token response contained:
- Access token
- Refresh token
- ID token

### Step 2: Request New Tokens

Sent a POST request to:

`http://localhost:8080/realms/oauth-learning/protocol/openid-connect/token`

Authorization:
- Type: Basic Auth
- Username: `orders-web`
- Password: Client secret

Body: `x-www-form-urlencoded`

| Key | Value |
|---|---|
| grant_type | refresh_token |
| refresh_token | Refresh token from initial response |

### Step 3: Token Response

Keycloak successfully returned:
- New access token
- New refresh token
- New ID token

### JWT Observations

| Claim | Observed value |
|---|---|
| `iss` | `http://localhost:8080/realms/oauth-learning` |
| `azp` | `orders-web` |
| `preferred_username` | `srilekha-oauth` |
| `aud` | `account` |
| `scope` | `openid email profile` |

The new access token had updated `iat` and `exp` values.

### Testing Results

- Successfully obtained initial tokens using Authorization Code flow.
- Successfully exchanged the refresh token for new tokens.
- No new user login was required.
- Tested the new access token against the Orders API.

### Key Learnings

- Refresh tokens allow applications to obtain new access tokens without repeating user authentication.
- Refresh tokens are sent to the Authorization Server, not the resource API.
- Refresh tokens must be securely stored.
- When refresh token rotation is enabled, applications should replace the old refresh token with the newly issued one.
- ID tokens and access tokens serve different purposes.

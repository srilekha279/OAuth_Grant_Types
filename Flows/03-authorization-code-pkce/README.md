
## 3. Authorization Code Flow with PKCE

### Objective

Implement Authorization Code flow with PKCE using a public client.

Scenario:
A Single Page Application (SPA) allows a user to log in through Keycloak and obtain an access token to call the Orders API.

### Keycloak Configuration

Created a new client in the `oauth-learning` realm.

**Client ID:** `orders-spa`

**Client type:** OpenID Connect

**Capability Configuration:**

| Setting | Value |
|---|---|
| Client authentication | OFF |
| Standard flow | ON |
| Direct access grants | OFF |
| Implicit flow | OFF |
| Service accounts roles | OFF |
| Authorization | OFF |
| Require PKCE | Enabled |
| PKCE Method | S256 |

**Login settings:**

Valid redirect URI:
`https://oauth.pstmn.io/v1/browser-callback`

No client secret was generated because this is a public client.

### Postman Configuration

Authorization type: OAuth 2.0

| Setting | Value |
|---|---|
| Grant Type | Authorization Code (With PKCE) |
| Callback URL | `https://oauth.pstmn.io/v1/browser-callback` |
| Auth URL | `http://localhost:8080/realms/oauth-learning/protocol/openid-connect/auth` |
| Access Token URL | `http://localhost:8080/realms/oauth-learning/protocol/openid-connect/token` |
| Client ID | `orders-spa` |
| Client Secret | Not required |
| Scope | `openid profile email` |
| Code Challenge Method | SHA-256 |

### Execution

1. Postman generated a PKCE code verifier and its SHA-256 code challenge.
2. Postman redirected the user to Keycloak for authentication.
3. The user logged in using the `srilekha-oauth` account.
4. Keycloak returned an authorization code to Postman's callback URL.
5. Postman exchanged the authorization code and code verifier for an access token.
6. The access token was used to call the Orders API.

### JWT Observations

| Claim | Observed value |
|---|---|
| `iss` | `http://localhost:8080/realms/oauth-learning` |
| `azp` | `orders-spa` |
| `preferred_username` | `srilekha-oauth` |
| `aud` | `account` |
| `scope` | `email profile` |
| `typ` | `Bearer` |

### Testing Results

- Successfully obtained an access token without a client secret.
- Successfully called the Orders API using the access token.
- Orders API returned `200 OK`.

### Key Learnings

- PKCE protects the authorization code exchange.
- Public clients cannot safely store a client secret.
- PKCE uses a `code_verifier` and a derived `code_challenge`.
- S256 means the code challenge is generated using SHA-256.
- PKCE helps prevent an intercepted authorization code from being exchanged without the original verifier.
- PKCE is an additional security mechanism used with Authorization Code flow; it is not a separate OAuth grant type.

**Note:** Audience validation is currently disabled in the Python API learning implementation. It will be covered in the .NET API implementation.

# Flow 6 – Implicit Grant

## 1. What is Implicit Grant?

The Implicit Grant is an OAuth 2.0 flow originally designed for browser-based applications (Single Page Applications).

In this flow:

- The browser redirects the user to the Identity Provider (Keycloak).
- The user logs in.
- Keycloak directly returns an access token in the URL fragment.
- JavaScript reads the access token.
- The browser uses the token to call the protected API.

Unlike the Authorization Code flow, there is no authorization code exchange.

**Note:** The Implicit Grant is deprecated for modern applications. Authorization Code + PKCE is recommended instead.

## 2. Keycloak Configuration

Created a dedicated client in Keycloak.

| Setting | Value |
|---|---|
| Realm | `oauth-learning` |
| Client ID | `orders-implicit` |
| Client type | OpenID Connect |
| Client authentication | OFF (Public client) |
| Standard flow | OFF |
| Direct access grants | OFF |
| Implicit flow | ON |
| Service accounts | OFF |
| Valid redirect URI | `http://127.0.0.1:5500/index.html` |

## 3. Application Structure

```text
FrontEnd/
├── index.html
├── script.js
└── style.css
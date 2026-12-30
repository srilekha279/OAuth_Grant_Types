
## 5. Device Authorization Grant (Device Code Flow)

### Objective

Understand how devices with limited input capabilities authenticate users without directly collecting their credentials.

### Real-world scenario

A smart TV or CLI application needs to authenticate a user.

The device displays a code, and the user completes authentication using another device, such as a laptop or mobile phone.

### Keycloak Configuration

Created a new client in the `oauth-learning` realm.

**Client ID:** `orders-device`

**Client type:** OpenID Connect

| Setting | Value |
|---|---|
| Client authentication | OFF |
| Authorization | OFF |
| Standard flow | OFF |
| Direct access grants | OFF |
| Implicit flow | OFF |
| Service accounts roles | OFF |
| OAuth 2.0 Device Authorization Grant | ON |

This is a public client and does not require a client secret.

### Step 1: Request Device Code

POST:

`http://localhost:8080/realms/oauth-learning/protocol/openid-connect/auth/device`

Authorization: No Auth

Body: `x-www-form-urlencoded`

| Key | Value |
|---|---|
| client_id | orders-device |
| scope | openid profile email |

Keycloak returned:
- device_code
- user_code
- verification_uri
- verification_uri_complete
- expires_in
- interval

### Step 2: User Authentication and Consent

1. Opened the verification URI in a browser.
2. Entered the user code.
3. Logged in using the Keycloak user account.
4. Reviewed the consent screen for Orders Device Application.
5. Approved the requested permissions.

Keycloak displayed Device Login Successful.

### Step 3: Exchange Device Code for Tokens

POST:

`http://localhost:8080/realms/oauth-learning/protocol/openid-connect/token`

Authorization: No Auth

Body: `x-www-form-urlencoded`

| Key | Value |
|---|---|
| grant_type | urn:ietf:params:oauth:grant-type:device_code |
| client_id | orders-device |
| device_code | Device code received in Step 1 |

Keycloak successfully returned access, refresh and ID tokens.

### Step 4: Testing

- Successfully obtained a device code.
- Completed user authentication in a separate browser.
- Approved the requested permissions.
- Successfully exchanged the device code for tokens.
- Tested the access token against the Orders API.

### Key Learnings

- Designed for devices with limited input capabilities.
- The device does not collect the user's password.
- User authentication happens directly with the Authorization Server.
- The user code is entered in the browser.
- The device code is used to request tokens.
- The device polls the token endpoint until authorization is completed or an error occurs.
- The polling interval and device code expiration must be respected.




## Programmatic Implementation (Python)

### Objective

Implement OAuth 2.0 Device Authorization Grant using Python.

This flow is useful for devices with limited input capabilities, such as smart TVs and command-line applications.

### Keycloak Configuration

Client ID: `orders-device`

Client authentication: OFF

OAuth 2.0 Device Authorization Grant: ON

No client secret is required.

### Implementation

File: `client.py`

The Python application performs these steps:

1. Requests a device code from Keycloak.
2. Receives the device code, user code and verification URL.
3. Displays the verification URL and user code.
4. User opens the URL in a browser and completes authentication.
5. Python polls the token endpoint while waiting for authorization.
6. Keycloak issues tokens after successful user authorization.
7. Python calls the Orders API using the access token.

### Run the Application

```powershell
py .\Flows\05-device-authorization\client.py
```

### Expected Result

After the user completes authentication in the browser, the Python application receives an access token and successfully calls the Orders API.

Expected API client:

`orders-device`

### Understanding Polling Responses

- `authorization_pending`: User has not completed authorization. Wait and retry.
- `slow_down`: Increase the polling interval.
- `access_denied`: User denied authorization.
- `expired_token`: Device code has expired.

### Security Observations

- Device codes must remain confidential.
- User codes are displayed to the user for authorization.
- Device codes have a limited lifetime.
- Applications must respect the polling interval returned by the authorization server.

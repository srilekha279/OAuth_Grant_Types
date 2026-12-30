
# 01 - OAuth 2.0 Client Credentials Grant

## 1. Objective

Understand how an application obtains an access token
using its own credentials, without a user logging in.

## 2. Real-world scenario

Adobe's backend needs to access a downstream API.

Adobe authenticates itself using:
- Client ID
- Client Secret

The Authorization Server validates these credentials
and issues an access token.

## 3. OAuth roles

| Role | Responsibility |
|---|---|
| Client | Application requesting access |
| Authorization Server | Issues access tokens |
| Resource Server | Hosts the protected API |
| Resource Owner | Not involved as a user in this grant |

## 4. Important OAuth parameters

| Parameter | Meaning |
|---|---|
| grant_type | Specifies the grant being used |
| client_id | Identifies the application |
| client_secret | Authenticates the application |
| scope | Permissions being requested |
| access_token | Token issued by the authorization server |
| token_type | Usually Bearer |
| expires_in | Token lifetime in seconds |

## 5. Token Request

POST /oauth/token

Content-Type: application/x-www-form-urlencoded

grant_type=client_credentials
&scope=read

Client authentication:
HTTP Basic Authentication

## 6. Expected Token Response

{
  "access_token": "example-token",
  "token_type": "Bearer",
  "expires_in": 300,
  "scope": "read"
}

## 7. Calling the protected API

GET /api/resource

Authorization: Bearer ACCESS_TOKEN

The Resource Server validates the token and
returns the protected resource.

## 8. Important observations

- No user login is involved.
- No authorization code is involved.
- No redirect URI is needed.
- No refresh token should be issued in this grant.
- Client credentials must remain confidential.

## 9. Security considerations

- Never expose the client secret in browser JavaScript.
- Use HTTPS in real deployments.
- Validate access tokens at the Resource Server.
- Grant only the necessary scopes.

## 10. Practice questions

1. Why is there no user login?
2. Why does the client need a secret?
3. What happens if the client secret is incorrect?
4. Why can't we send the client secret to Angular?
5. What is the difference between client authentication
   and access-token authentication?
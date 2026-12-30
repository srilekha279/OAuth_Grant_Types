
import base64
import json

token = input("Paste your access token: ").strip()

# A JWT contains three parts separated by dots
parts = token.split(".")

if len(parts) != 3:
    print("This does not look like a JWT.")
else:
    payload = parts[1]

    # Add Base64 padding if required
    payload += "=" * (-len(payload) % 4)

    decoded = base64.urlsafe_b64decode(payload)

    claims = json.loads(decoded)

    print("\nDecoded JWT Payload:\n")
    print(json.dumps(claims, indent=4))

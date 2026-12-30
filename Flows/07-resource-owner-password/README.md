(myvenv) PS C:\Users\padma\OneDrive\Desktop\Sri_Lekha\OAuth_Grant_Types> py .\Flows\07-resource-owner-password\client.py
Requesting access token using ROPC...
Access token received successfully.
Calling Orders API...
Orders API response:
200
{'message': 'Orders retrieved successfully', 'client': 'orders-password-legacy', 'orders': [{'id': 1, 'product': 'Laptop'}, {'id': 2, 'product': 'Keyboard'}]}
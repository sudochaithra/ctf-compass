# JWT forgery

The app trusted the alg header of a jwt. Changing it to none in Burp Suite and setting role to admin gave access to the admin endpoint. jwt_tool automated the token tampering.

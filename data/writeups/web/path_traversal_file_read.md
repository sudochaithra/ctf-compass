# Path traversal file read

A download parameter accepted dot-dot-slash sequences. ffuf found the hidden parameter and path traversal read the config file, which leaked a secret key for lfi on the log viewer.

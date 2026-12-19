# Template injection in greeting card

The greeting card page rendered user input inside a Jinja template. An ssti payload reached the config object and escalated to rce, reading environment variables from the server.

# Format string leak

A printf call used user input as the format string. Leaking stack values with gdb revealed a canary and pointers, then a got overwrite redirected execution.

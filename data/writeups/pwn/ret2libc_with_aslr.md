# ret2libc with ASLR

Leaking a libc address through puts defeated aslr. The second stage ret2libc called system with a binsh string, and one_gadget gave a backup shell.

# Stack buffer overflow

The binary read input with gets into a small buffer. Ghidra showed the layout, gdb found the offset, and pwntools overwrote the return address to jump to the win function.

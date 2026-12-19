"""Writes the SAMPLE corpus (hand-written, not scraped) into data/writeups/<category>/.
Replace with real writeups any time: drop .md files into data/writeups/<category>/."""
import pathlib

DEMO = {
    "web": [
        ("SQL injection login bypass", "The login form built its query by string concatenation. A union payload in the username field showed the column count, and sqlmap dumped the users table. Logged in as admin with Burp Suite replaying the request."),
        ("JWT forgery", "The app trusted the alg header of a jwt. Changing it to none in Burp Suite and setting role to admin gave access to the admin endpoint. jwt_tool automated the token tampering."),
        ("Path traversal file read", "A download parameter accepted dot-dot-slash sequences. ffuf found the hidden parameter and path traversal read the config file, which leaked a secret key for lfi on the log viewer."),
        ("IDOR on invoices", "Invoice numbers were sequential and the server never checked ownership. Iterating ids in Burp Suite Intruder exposed every customer invoice, a classic idor with broken access control."),
        ("Template injection in greeting card", "The greeting card page rendered user input inside a Jinja template. An ssti payload reached the config object and escalated to rce, reading environment variables from the server."),
        ("XXE file disclosure", "The XML upload parser resolved external entities. An xxe payload pointing at a local file returned its contents in the response, and gobuster found the upload endpoint first."),
    ],
    "crypto": [
        ("RSA small exponent", "RSA with e=3 and a short message meant the ciphertext was a perfect cube. The integer cube root in sagemath gave the plaintext without factoring the modulus."),
        ("Repeating-key XOR", "The ciphertext used repeating key xor. Hamming distance guessed the key length, then frequency analysis on each column in cyberchef revealed the key."),
        ("Padding oracle", "The server leaked padding errors on a cbc encrypted cookie. A padding oracle attack decrypted the ciphertext block by block and forged an admin cookie."),
        ("ECB penguin", "Images were encrypted with aes in ecb mode, so identical blocks produced identical ciphertext. The outline of the picture stayed visible and byte-at-a-time recovery leaked the secret suffix."),
        ("Hash length extension", "The signature was sha256 of secret plus message. A hash length extension appended data to the message and produced a valid signature without knowing the secret."),
        ("Weak Diffie-Hellman", "The server used a small prime for diffie-hellman. Computing the discrete log with baby-step giant-step in pycryptodome helpers recovered the shared secret and decrypted traffic."),
    ],
    "pwn": [
        ("Stack buffer overflow", "The binary read input with gets into a small buffer. Ghidra showed the layout, gdb found the offset, and pwntools overwrote the return address to jump to the win function."),
        ("ret2win ROP", "NX blocked shellcode, so a rop chain built with ROPgadget and pwntools set up the argument register and called the win function to print the contents."),
        ("Format string leak", "A printf call used user input as the format string. Leaking stack values with gdb revealed a canary and pointers, then a got overwrite redirected execution."),
        ("ret2libc with ASLR", "Leaking a libc address through puts defeated aslr. The second stage ret2libc called system with a binsh string, and one_gadget gave a backup shell."),
        ("Heap use after free", "Freed notes stayed in the list. A heap overflow plus use after free let tcache poisoning allocate a chunk near the free hook, pointing it at system."),
        ("Shellcode on the stack", "With NX disabled the program ran input as code. pwntools shellcraft generated shellcode, and a nop sled made the jump address forgiving."),
    ],
    "forensics": [
        ("Hidden data in PNG", "The image looked normal but binwalk showed an embedded zip. zsteg and steghide checked lsb steganography, and exiftool exposed a comment field with the zip password."),
        ("Wireshark pcap", "Opened the pcap in Wireshark, followed the tcp stream and did packet analysis. Credentials travelled over http, and tshark exported the transferred file."),
        ("Memory dump", "Volatility handled the memory forensics: pslist and cmdline exposed a suspicious process, and a hashdump plugin extracted the user password hash for hashcat."),
        ("Deleted file on a disk image", "The disk image held a deleted document. Autopsy listed unallocated space and file carving with foremost restored the file, a deleted pdf with the hidden text."),
        ("Registry persistence", "A Windows disk forensics case: regripper parsed the NTUSER hive and revealed a run key that started a payload at login, which dated the intrusion."),
        ("DNS exfiltration", "The pcap showed oddly long dns queries. Reassembling the base64 subdomains with tshark and cyberchef rebuilt the stolen archive."),
    ],
    "reverse": [
        ("Crackme with strcmp", "ltrace showed a strcmp against the secret, so the password appeared in plain view. Ghidra confirmed the comparison in the reverse engineering pass."),
        ("Packed binary", "The sample was packed with upx. Unpacking restored the real entry point, and gdb stepped through the decryption loop to read the key."),
        ("Keygen with z3", "The licence check was a chain of arithmetic constraints. Modelling them in z3 produced a valid key, a small taste of symbolic execution with angr as the alternative."),
        ("Anti-debugging trick", "The program called ptrace on itself to detect gdb. Patching the check in Ghidra bypassed the anti-debugging and the flag decrypted normally."),
        ("Obfuscated Python bytecode", "The script shipped as obfuscated bytecode. Decompiling it exposed a xor loop with a hardcoded key, and a short script reproduced the decryption."),
        ("Android APK secrets", "Unzipping the apk and decompiling the dex files revealed a hardcoded api key and a base64 string; strings and radare2 helped find the native library check."),
    ],
}

if __name__ == "__main__":
    for cat, items in DEMO.items():
        d = pathlib.Path("data/writeups") / cat
        d.mkdir(parents=True, exist_ok=True)
        for title, body in items:
            name = title.lower().replace(" ", "_").replace("-", "_") + ".md"
            (d / name).write_text(f"# {title}\n\n{body}\n", encoding="utf-8")
    print("sample writeups created")

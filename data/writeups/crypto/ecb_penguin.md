# ECB penguin

Images were encrypted with aes in ecb mode, so identical blocks produced identical ciphertext. The outline of the picture stayed visible and byte-at-a-time recovery leaked the secret suffix.

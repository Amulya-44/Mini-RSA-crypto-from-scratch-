import secrets

def is_prime_miller_rabin(n, k=40):
    if n == 2 or n == 3:
        return True
    if n % 2 == 0 or n <= 1:
        return False

    r, d = 0, n - 1
    while d % 2 == 0:
        r += 1
        d //= 2

    for _ in range(k):
        a = secrets.randbelow(n - 3) + 2
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True

def generate_large_prime(bits):
    while True:
        candidate = secrets.randbits(bits)
        candidate |= (1 << (bits - 1)) | 1

        if is_prime_miller_rabin(candidate):
            return candidate

def extended_gcd(a, b):
    old_r, r = a, b
    old_s, s = 1, 0
    old_t, t = 0, 1

    while r != 0:
        quotient = old_r // r
        old_r, r = r, old_r - quotient * r
        old_s, s = s, old_s - quotient * s
        old_t, t = t, old_t - quotient * t

    return old_r, old_s, old_t

def toient(p, q):
    return (p - 1) * (q - 1)


print("========================================")
print("        RSA Encryption / Decryption      ")
print("========================================\n")

print("[*] Generating prime p (1024 bits)...")
p = generate_large_prime(1024)
print("    done.")

print("[*] Generating prime q (1024 bits)...")
q = generate_large_prime(1024)
print("    done.")

modulo = p * q
phi = toient(p, q)

public_exponent = 65537  # Fermat prime, standard RSA public exponent

gcd, x, y = extended_gcd(public_exponent, phi)
private_exponent = x % phi

print("\n[*] Generating public key (e, n)...")
print(f"    e = {public_exponent}")
print(f"    n = {modulo}")

print("\n[*] Generating private key (d, n)...")
print(f"    d = {private_exponent}")

print("\n----------------------------------------")
text = input("Enter a text to encrypt: ")

text_bytes = text.encode('utf-8')
text_int = int.from_bytes(text_bytes, byteorder='big')

print("\n[*] Encrypting message with public key...")
ciphertext = pow(text_int, public_exponent, modulo)
print(f"    Encrypted message (number): {ciphertext}")

print("\n[*] Decrypting message with private key...")
decryption = pow(ciphertext, private_exponent, modulo)

byte_length = (decryption.bit_length() + 7) // 8
message_bytes = decryption.to_bytes(byte_length, byteorder='big')
original_text = message_bytes.decode('utf-8')

print(f"    Decrypted message: {original_text}")

print("\n----------------------------------------")
print("Summary")
print("----------------------------------------")
print(f"Original text : {text}")
print(f"Encrypted     : {ciphertext}")
print(f"Decrypted     : {original_text}")
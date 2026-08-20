# RSA Encryption / Decryption (from scratch, in Python)

A minimal, dependency-free implementation of RSA public-key encryption, built
from first principles: primality testing, modular exponentiation, and the
extended Euclidean algorithm — no `cryptography` or `pycryptodome` libraries used.

> ⚠️ **Educational use only.** This is a from-scratch teaching implementation.
> It has no padding scheme (e.g. OAEP), so it is vulnerable to standard textbook-RSA
> weaknesses and should never be used to protect real data. For real-world
> encryption, use a vetted library like `cryptography` (Python) or `libsodium`.

---
## Output

<img width="1789" height="916" alt="image" src="https://github.com/user-attachments/assets/cea2eb15-d450-471d-9b50-66eaa42b5ab7" />
<img width="1793" height="247" alt="image" src="https://github.com/user-attachments/assets/abc2659f-ae39-4d0f-92a5-85c891d758e5" />

---
## How it works

### 1. Key generation

RSA keys come from two large prime numbers, kept secret, and a public modulus
built from them.

1. **Pick two large primes**, `p` and `q`. This script generates 1024-bit
   primes using the [Miller–Rabin primality test](https://en.wikipedia.org/wiki/Miller%E2%80%93Rabin_primality_test),
   a probabilistic test that repeatedly tries to "witness" that a number is
   composite. Run enough times (40 rounds here), the chance of a false
   positive is astronomically small.

2. **Compute the modulus**:

   ```
   n = p * q
   ```

   `n` is published as part of the public key. Its security rests entirely
   on the fact that, given only `n`, finding `p` and `q` back (factoring) is
   computationally infeasible for large enough primes.

3. **Compute Euler's totient**:

   ```
   φ(n) = (p - 1)(q - 1)
   ```

   `φ(n)` counts how many numbers below `n` are coprime to `n`. It's the
   engine behind why encryption and decryption undo each other (see below).
   Crucially, φ(n) can only be computed if you know `p` and `q` individually
   — knowing `n` alone isn't enough. This is why φ(n) stays secret.

4. **Choose the public exponent**, `e`. This script uses `65537` (a Fermat
   prime), the near-universal standard choice — large enough to resist
   small-exponent attacks, small enough to make encryption fast, and always
   coprime to φ(n) in practice.

5. **Compute the private exponent**, `d`, as the modular inverse of `e` mod
   φ(n):

   ```
   d ≡ e⁻¹ (mod φ(n))
   ```

   This is solved with the **extended Euclidean algorithm**, which finds
   integers `x, y` such that `e*x + φ(n)*y = gcd(e, φ(n))`. Since `e` and
   φ(n) are coprime, `gcd = 1`, so `x` is exactly the modular inverse we want
   (taken mod φ(n) to land in range).

Result: **public key** `(e, n)` — shareable with anyone. **Private key**
`(d, n)` — never shared.

### 2. Encryption

A message is first converted to an integer `m` (its bytes read as one big
number), then:

```
c = m^e mod n
```

This is fast modular exponentiation (`pow(m, e, n)` in Python uses
square-and-multiply under the hood, not naive repeated multiplication).

### 3. Decryption

```
m = c^d mod n
```

### Why decryption undoes encryption

Substituting, decryption computes `m^(e*d) mod n`. Because `d` was built as
the modular inverse of `e` mod φ(n), we know `e*d ≡ 1 (mod φ(n))`, i.e.
`e*d = 1 + k·φ(n)` for some integer `k`. By **Euler's theorem**, for any `m`
coprime to `n`:

```
m^φ(n) ≡ 1 (mod n)
```

so:

```
m^(e*d) = m^(1 + k·φ(n)) = m · (m^φ(n))^k ≡ m · 1^k ≡ m (mod n)
```

That's the entire trick: `e` and `d` are constructed specifically so that
raising to `e` then `d` (in either order) returns you to the original
message, mod `n`.

### Why it's secure (as far as we know)

Anyone can see `e` and `n`. To recover `d` the way we generated it, an
attacker would need φ(n), which requires knowing `p` and `q` — i.e.
**factoring `n`**. For a 2048-bit `n` (two 1024-bit primes, as this script
generates), the best known classical factoring algorithms (e.g. the General
Number Field Sieve) would take longer than the age of the universe on
current hardware. That gap — trivial to multiply `p * q`, infeasible to
reverse — is the one-way function RSA's security is built on.

*(Caveat: a large enough quantum computer running Shor's algorithm could
factor `n` efficiently. RSA is not considered "post-quantum secure.")*

---

## Live demo

### Toy example (small numbers, by hand)

To make the math concrete, here's the exact same process with small numbers
you could work out on paper:

```
p = 61, q = 53
n = p * q = 3233
φ(n) = (61-1)*(53-1) = 3120
e = 17                          (coprime to 3120)
d = e⁻¹ mod φ(n) = 2753         (via extended Euclidean algorithm)

message m = 65
ciphertext  c = 65^17 mod 3233 = 2790
decrypted   m = 2790^2753 mod 3233 = 65   ✓ matches original
```

### Running the actual script

```
$ python3 rsa_encryption_and_decryption.py
========================================
        RSA Encryption / Decryption
========================================

[*] Generating prime p (1024 bits)...
    done.
[*] Generating prime q (1024 bits)...
    done.

[*] Generating public key (e, n)...
    e = 65537
    n = 15309175470948470083...  (617-digit number)

[*] Generating private key (d, n)...
    d = 5264784728691222038...  (617-digit number)

----------------------------------------
Enter a text to encrypt: Hello, RSA World!

[*] Encrypting message with public key...
    Encrypted message (number): 14941314090107860878...

[*] Decrypting message with private key...
    Decrypted message: Hello, RSA World!

----------------------------------------
Summary
----------------------------------------
Original text : Hello, RSA World!
Encrypted     : 14941314090107860878...
Decrypted     : Hello, RSA World!
```

(Full numbers are ~617 digits long for a 2048-bit key — truncated above for
readability. Run it yourself to see the real thing.)

### Try it

```bash
python3 rsa_encryption_and_decryption.py
```

Key generation takes a few seconds (generating two 1024-bit provable-prime
candidates via Miller–Rabin isn't instant). Enter any text when prompted.

---

## Known limitations

- **No padding (textbook RSA).** Real systems use OAEP padding to prevent
  deterministic-ciphertext and other structural attacks. This script
  encrypts raw integer messages directly.
- **Message length is capped by key size.** The integer representation of
  the message must be smaller than `n`, so very long inputs will fail.
- **Not constant-time.** Python's `pow()` isn't guaranteed timing-attack
  resistant the way a hardened crypto library's would be.

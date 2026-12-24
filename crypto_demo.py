"""Common cryptographic functions. Install first: pip install cryptography"""
import hashlib, hmac, os, secrets
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ed25519, padding, rsa, x25519
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

msg = b"Hello, secure world"

# 1. Hashing: integrity (one-way, no key)
print("SHA-256 :", hashlib.sha256(msg).hexdigest())
print("SHA3-256:", hashlib.sha3_256(msg).hexdigest())

# 2. HMAC: integrity and authenticity with a shared key
key = secrets.token_bytes(32)
tag = hmac.new(key, msg, hashlib.sha256).digest()
print("HMAC ok :", hmac.compare_digest(tag, hmac.new(key, msg, hashlib.sha256).digest()))

# 3. Password hashing: slow and salted
def hash_password(pw, salt=None):
    salt = salt or os.urandom(16)
    return salt, hashlib.scrypt(pw.encode(), salt=salt, n=2**14, r=8, p=1)

salt, stored = hash_password("correct horse")
print("Password ok:", hmac.compare_digest(stored, hash_password("correct horse", salt)[1]))

# 4. Symmetric encryption: AES-256-GCM (never reuse a nonce with the same key)
aes = AESGCM(AESGCM.generate_key(bit_length=256))
nonce = os.urandom(12)
ct = aes.encrypt(nonce, msg, b"header")
print("AES-GCM :", aes.decrypt(nonce, ct, b"header"))

# 5. Asymmetric encryption: RSA-OAEP (public key encrypts, private decrypts)
private = rsa.generate_private_key(public_exponent=65537, key_size=3072)
oaep = padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
print("RSA-OAEP:", private.decrypt(private.public_key().encrypt(msg, oaep), oaep))

# 6. Digital signature: Ed25519 (private signs, public verifies)
signer = ed25519.Ed25519PrivateKey.generate()
signature = signer.sign(msg)
signer.public_key().verify(signature, msg)  # raises InvalidSignature if tampered
print("Signature ok: True")

# 7. Key exchange: X25519 + HKDF
a, b = x25519.X25519PrivateKey.generate(), x25519.X25519PrivateKey.generate()
def derive(shared):
    return HKDF(algorithm=hashes.SHA256(), length=32, salt=None, info=b"demo").derive(shared)
print("Shared keys match:", derive(a.exchange(b.public_key())) == derive(b.exchange(a.public_key())))

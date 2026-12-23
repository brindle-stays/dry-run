"""Our own small issuer of access tokens. In a company this is the sign-in service.

It signs with a private key. A tool server knows only the public one: it can check a
token and can't make one.
"""
import time
from pathlib import Path

import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec

MADE = Path(__file__).parent / "made"
ISSUER = "http://localhost:8500/issuer"
TOOLS = "http://localhost:8500/mcp"            # the address of our tool server
MAIL = "http://localhost:8590/mail"            # another service of the same company
PRIVATE, PUBLIC = MADE / "issuer-key.pem", MADE / "issuer-public.pem"


def make_keys():
    """Once for each start. The folder stays out of the repository."""
    MADE.mkdir(exist_ok=True)
    key = ec.generate_private_key(ec.SECP256R1())
    PRIVATE.write_bytes(key.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption()))
    PUBLIC.write_bytes(key.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo))


def token(caller, audience=TOOLS):
    """A token says who calls, for which server it is good, and until when."""
    return jwt.encode(
        {"iss": ISSUER, "client_id": caller, "aud": audience, "scope": "tools",
         "exp": int(time.time()) + 3_600},
        PRIVATE.read_bytes(), algorithm="ES256")

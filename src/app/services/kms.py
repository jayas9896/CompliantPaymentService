# In a real app, this would wrap AWS KMS or HashiCorp Vault.
# For this V1, we will implement Local Encryption using Fernet (Symmetric).

from cryptography.fernet import Fernet
from typing import Optional

# Generated once for demo purposes. In prod, load from secure env var.
# settings.SECRET_KEY is used here to derive, but in real life use dedicated KEK.
class KMSService:
    def __init__(self, master_key: str):
        # Master key must be 32 url-safe base64-encoded bytes. 
        # For simplicity, we assume master_key provided is valid or we generate one.
        # Here we just generate a new one if not valid, but in reality 
        # we'd rely on settings.
        try:
            self.fernet = Fernet(master_key)
        except Exception:
            # Fallback for demo if key is invalid format (don't do this in prod)
            self.fernet = Fernet(Fernet.generate_key())

    def encrypt(self, data: str) -> str:
        return self.fernet.encrypt(data.encode()).decode()

    def decrypt(self, token: str) -> str:
        return self.fernet.decrypt(token.encode()).decode()

# Singleton
# We need a valid 32-byte base64 key.
# Let's generate one for this run.
_key = Fernet.generate_key()
kms = KMSService(_key)

"""Encryption / Decryption Tool package.

Public API:
    generate_key, save_key, load_key   -> key management (key_manager.py)
    encrypt_text, decrypt_text         -> text encryption (cipher.py)
    encrypt_file, decrypt_file         -> file encryption (cipher.py)
"""

from .key_manager import generate_key, save_key, load_key
from .cipher import encrypt_text, decrypt_text, encrypt_file, decrypt_file
from .exceptions import CryptoToolError, KeyFileError, DecryptionError

__all__ = [
    "generate_key", "save_key", "load_key",
    "encrypt_text", "decrypt_text", "encrypt_file", "decrypt_file",
    "CryptoToolError", "KeyFileError", "DecryptionError",
]
__version__ = "1.0.0"

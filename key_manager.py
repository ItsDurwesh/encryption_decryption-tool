"""Key management: generate, save and load a secret encryption key.

We use Fernet (from the `cryptography` library). A Fernet key is 32 random
bytes (URL-safe base64 encoded) used for:
    * AES-128 in CBC mode  -> confidentiality (encryption)
    * HMAC-SHA256          -> integrity / authenticity (tamper detection)
"""

import os
import stat
from pathlib import Path

from cryptography.fernet import Fernet

from .exceptions import KeyFileError

DEFAULT_KEY_PATH = Path("keys") / "secret.key"


def generate_key() -> bytes:
    """Return a new random, cryptographically secure Fernet key."""
    return Fernet.generate_key()


def save_key(key: bytes, path=DEFAULT_KEY_PATH, overwrite: bool = False) -> Path:
    """Save `key` to `path`.

    Safety rules (from the project's ethical note - losing the key means the
    data can never be decrypted):
        * An existing key file is NEVER overwritten unless overwrite=True.
        * The file is restricted to the owner (chmod 600) where supported.
    """
    path = Path(path)
    if path.exists() and not overwrite:
        raise KeyFileError(
            f"Key file '{path}' already exists. Refusing to overwrite it - "
            "you would permanently lose access to data encrypted with it. "
            "Use overwrite=True / --force only if you are sure."
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(key)
    try:
        os.chmod(path, stat.S_IRUSR | stat.S_IWUSR)  # owner read/write only
    except OSError:
        pass  # e.g. some Windows file systems; not fatal
    return path


def load_key(path=DEFAULT_KEY_PATH) -> bytes:
    """Load and validate a key from `path`."""
    path = Path(path)
    if not path.is_file():
        raise KeyFileError(
            f"Key file '{path}' not found. Generate one first "
            "(menu option 1 or: python main.py generate-key)."
        )
    key = path.read_bytes().strip()
    try:
        Fernet(key)  # validates length + base64 format
    except (ValueError, TypeError) as exc:
        raise KeyFileError(f"Key file '{path}' does not contain a valid key.") from exc
    return key

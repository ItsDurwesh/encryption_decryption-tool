"""Encrypt / decrypt text and files using a Fernet key."""

from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken

from .exceptions import DecryptionError, KeyFileError


def _fernet(key: bytes) -> Fernet:
    try:
        return Fernet(key)
    except (ValueError, TypeError) as exc:
        raise KeyFileError("The supplied key is invalid.") from exc


def encrypt_text(plain_text: str, key: bytes) -> str:
    """Encrypt a string; returns a URL-safe base64 token (str) safe to copy/paste."""
    token = _fernet(key).encrypt(plain_text.encode("utf-8"))
    return token.decode("ascii")


def decrypt_text(token: str, key: bytes) -> str:
    """Decrypt a token produced by encrypt_text. Raises DecryptionError on failure."""
    try:
        return _fernet(key).decrypt(token.strip().encode("ascii")).decode("utf-8")
    except InvalidToken as exc:
        raise DecryptionError(
            "Decryption failed: wrong key, or the message was corrupted/tampered with."
        ) from exc
    except UnicodeEncodeError as exc:
        raise DecryptionError("The encrypted text contains invalid characters.") from exc


def encrypt_file(src, key: bytes, dest=None) -> Path:
    """Encrypt file `src` -> `dest` (default: src + '.enc'). Original is kept."""
    src = Path(src)
    if not src.is_file():
        raise FileNotFoundError(f"Input file '{src}' not found.")
    dest = Path(dest) if dest else src.with_name(src.name + ".enc")
    dest.write_bytes(_fernet(key).encrypt(src.read_bytes()))
    return dest


def decrypt_file(src, key: bytes, dest=None) -> Path:
    """Decrypt file `src` -> `dest` (default: strips '.enc', else adds '.dec')."""
    src = Path(src)
    if not src.is_file():
        raise FileNotFoundError(f"Input file '{src}' not found.")
    if dest is None:
        dest = src.with_suffix("") if src.suffix == ".enc" else src.with_name(src.name + ".dec")
    dest = Path(dest)
    try:
        data = _fernet(key).decrypt(src.read_bytes())
    except InvalidToken as exc:
        raise DecryptionError(
            "Decryption failed: wrong key, or the file was corrupted/tampered with."
        ) from exc
    dest.write_bytes(data)
    return dest

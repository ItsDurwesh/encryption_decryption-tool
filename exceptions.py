"""Custom exceptions so the CLI can show friendly, specific error messages."""


class CryptoToolError(Exception):
    """Base class for all errors raised by this tool."""


class KeyFileError(CryptoToolError):
    """The key file is missing, unreadable, malformed, or would be overwritten."""


class DecryptionError(CryptoToolError):
    """Decryption failed: wrong key, or the data was corrupted / tampered with."""

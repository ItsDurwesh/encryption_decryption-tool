"""Automated tests. Run from the project root:  python -m unittest discover -v tests"""

import tempfile
import unittest
from pathlib import Path

from crypto_tool import (
    DecryptionError, KeyFileError, decrypt_file, decrypt_text, encrypt_file,
    encrypt_text, generate_key, load_key, save_key,
)


class KeyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "k.key"

    def tearDown(self):
        self.tmp.cleanup()

    def test_save_and_load_roundtrip(self):
        key = generate_key()
        save_key(key, self.path)
        self.assertEqual(load_key(self.path), key)

    def test_keys_are_unique(self):
        self.assertNotEqual(generate_key(), generate_key())

    def test_no_silent_overwrite(self):
        save_key(generate_key(), self.path)
        with self.assertRaises(KeyFileError):
            save_key(generate_key(), self.path)

    def test_overwrite_allowed_when_forced(self):
        save_key(generate_key(), self.path)
        new = generate_key()
        save_key(new, self.path, overwrite=True)
        self.assertEqual(load_key(self.path), new)

    def test_missing_key_file(self):
        with self.assertRaises(KeyFileError):
            load_key(self.path)

    def test_invalid_key_file(self):
        self.path.write_text("not a real key")
        with self.assertRaises(KeyFileError):
            load_key(self.path)


class TextTests(unittest.TestCase):
    def setUp(self):
        self.key = generate_key()

    def test_roundtrip(self):
        msg = "P@ssw0rd! 🔐 unicode ok"
        self.assertEqual(decrypt_text(encrypt_text(msg, self.key), self.key), msg)

    def test_ciphertext_differs_from_plaintext(self):
        self.assertNotIn("secret", encrypt_text("secret", self.key))

    def test_same_message_gives_different_tokens(self):
        # Fernet uses a random IV, so tokens differ each time
        self.assertNotEqual(encrypt_text("a", self.key), encrypt_text("a", self.key))

    def test_wrong_key_fails(self):
        token = encrypt_text("hello", self.key)
        with self.assertRaises(DecryptionError):
            decrypt_text(token, generate_key())

    def test_tampered_token_fails(self):
        token = encrypt_text("hello", self.key)
        bad = token[:-4] + ("AAAA" if not token.endswith("AAAA") else "BBBB")
        with self.assertRaises(DecryptionError):
            decrypt_text(bad, self.key)

    def test_garbage_input_fails(self):
        with self.assertRaises(DecryptionError):
            decrypt_text("garbage", self.key)

    def test_invalid_key_rejected(self):
        with self.assertRaises(KeyFileError):
            encrypt_text("x", b"short")


class FileTests(unittest.TestCase):
    def test_file_roundtrip(self):
        key = generate_key()
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "note.txt"
            src.write_bytes(b"confidential notes\n")
            enc = encrypt_file(src, key)
            self.assertEqual(enc.name, "note.txt.enc")
            self.assertNotEqual(enc.read_bytes(), src.read_bytes())
            src.unlink()
            out = decrypt_file(enc, key)
            self.assertEqual(out.read_bytes(), b"confidential notes\n")

    def test_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            encrypt_file("does_not_exist.txt", generate_key())

    def test_file_wrong_key(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "a.txt"
            src.write_text("x")
            enc = encrypt_file(src, generate_key())
            with self.assertRaises(DecryptionError):
                decrypt_file(enc, generate_key())


if __name__ == "__main__":
    unittest.main()

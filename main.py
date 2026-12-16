#!/usr/bin/env python3
"""Encryption / Decryption Tool - command line entry point.

Two ways to use it:
    1) Interactive menu:   python main.py
    2) Direct commands:    python main.py generate-key
                           python main.py encrypt "my secret"
                           python main.py decrypt "<token>"
                           python main.py encrypt-file samples/sample.txt
                           python main.py decrypt-file samples/sample.txt.enc
"""

import argparse
import getpass
import sys

from crypto_tool import (
    CryptoToolError, decrypt_file, decrypt_text, encrypt_file, encrypt_text,
    generate_key, load_key, save_key,
)
from crypto_tool.key_manager import DEFAULT_KEY_PATH


# ---------------------------------------------------------------- actions
def do_generate(key_path, force=False):
    path = save_key(generate_key(), key_path, overwrite=force)
    print(f"[OK] New secret key saved to: {path}")
    print("[!] Keep this file safe and private. If you lose it, encrypted data "
          "can NOT be recovered.")


def do_encrypt(text, key_path):
    print("\nEncrypted message (copy this):\n" + encrypt_text(text, load_key(key_path)))


def do_decrypt(token, key_path):
    print("\nDecrypted message:\n" + decrypt_text(token, load_key(key_path)))


def do_encrypt_file(path, key_path):
    print(f"[OK] Encrypted file written to: {encrypt_file(path, load_key(key_path))}")


def do_decrypt_file(path, key_path):
    print(f"[OK] Decrypted file written to: {decrypt_file(path, load_key(key_path))}")


# ---------------------------------------------------------------- menu
MENU = """
==========================================
   ENCRYPTION / DECRYPTION TOOL
==========================================
 1. Generate a new secret key
 2. Encrypt a message
 3. Decrypt a message
 4. Encrypt a file
 5. Decrypt a file
 6. Exit
"""


def interactive(key_path):
    while True:
        print(MENU)
        choice = input("Choose an option (1-6): ").strip()
        try:
            if choice == "1":
                try:
                    do_generate(key_path)
                except CryptoToolError as err:
                    print(f"[ERROR] {err}")
                    if input("Overwrite the existing key anyway? (yes/no): ").strip().lower() == "yes":
                        do_generate(key_path, force=True)
            elif choice == "2":
                # getpass hides typing, useful for passwords
                do_encrypt(getpass.getpass("Enter message to encrypt (hidden): "), key_path)
            elif choice == "3":
                do_decrypt(input("Paste the encrypted message: "), key_path)
            elif choice == "4":
                do_encrypt_file(input("Path of file to encrypt: ").strip(), key_path)
            elif choice == "5":
                do_decrypt_file(input("Path of .enc file to decrypt: ").strip(), key_path)
            elif choice == "6":
                print("Goodbye! Remember: keep your key safe.")
                return 0
            else:
                print("[ERROR] Invalid choice, please enter 1-6.")
        except (CryptoToolError, FileNotFoundError) as err:
            print(f"[ERROR] {err}")


# ---------------------------------------------------------------- CLI
def build_parser():
    p = argparse.ArgumentParser(description="Encrypt and decrypt text/files with a secret key.")
    p.add_argument("--key", default=str(DEFAULT_KEY_PATH),
                   help=f"path to key file (default: {DEFAULT_KEY_PATH})")
    sub = p.add_subparsers(dest="command")

    g = sub.add_parser("generate-key", help="create and save a new secret key")
    g.add_argument("--force", action="store_true", help="overwrite an existing key (DANGEROUS)")

    e = sub.add_parser("encrypt", help="encrypt a text message")
    e.add_argument("text")
    d = sub.add_parser("decrypt", help="decrypt an encrypted message")
    d.add_argument("token")
    ef = sub.add_parser("encrypt-file", help="encrypt a file (creates <file>.enc)")
    ef.add_argument("path")
    df = sub.add_parser("decrypt-file", help="decrypt a .enc file")
    df.add_argument("path")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command is None:
            return interactive(args.key)
        if args.command == "generate-key":
            do_generate(args.key, args.force)
        elif args.command == "encrypt":
            do_encrypt(args.text, args.key)
        elif args.command == "decrypt":
            do_decrypt(args.token, args.key)
        elif args.command == "encrypt-file":
            do_encrypt_file(args.path, args.key)
        elif args.command == "decrypt-file":
            do_decrypt_file(args.path, args.key)
        return 0
    except (CryptoToolError, FileNotFoundError) as err:
        print(f"[ERROR] {err}", file=sys.stderr)
        return 1
    except (KeyboardInterrupt, EOFError):
        print("\nCancelled.")
        return 130


if __name__ == "__main__":
    sys.exit(main())

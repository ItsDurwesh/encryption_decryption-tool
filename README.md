# Encryption / Decryption Tool (Python)

A foundational cybersecurity project that encrypts and decrypts text (and files)
using the **Fernet** scheme from Python's `cryptography` library.

## Features
- Generate a secure random secret key and save it to a file
- Encrypt a message -> copy-paste-safe token
- Decrypt a token back to the original message using the saved key
- Bonus: encrypt / decrypt whole files
- Refuses to overwrite an existing key (losing the key = losing the data)
- Detects wrong keys and tampered data
- 16 automated unit tests

## Project structure
```
encryption_decryption_tool/
|-- main.py                 # Entry point: interactive menu + command-line
|-- requirements.txt        # Dependencies (cryptography)
|-- README.md               # This file
|-- crypto_tool/            # Core package
|   |-- __init__.py         # Public API
|   |-- key_manager.py      # generate / save / load key
|   |-- cipher.py           # encrypt / decrypt text & files
|   `-- exceptions.py       # Custom error classes
|-- tests/test_crypto.py    # Unit tests
|-- keys/                   # Where secret.key is stored (git-ignored)
|-- samples/sample.txt      # Demo file for file encryption
`-- docs/Project_Documentation.docx   # Full detailed documentation
```

## Setup
```
python -m venv venv
venv\Scripts\activate          # Windows   (Linux/macOS: source venv/bin/activate)
pip install -r requirements.txt
```

## Run
Interactive menu:
```
python main.py
```
Or direct commands:
```
python main.py generate-key
python main.py encrypt "MyPassword@123"
python main.py decrypt "<paste token here>"
python main.py encrypt-file samples/sample.txt
python main.py decrypt-file samples/sample.txt.enc
```
Use a different key file with `--key path/to/file.key` (before the command).

## Run tests
```
python -m unittest discover -v tests
```

## Ethical note
Use encryption ethically and responsibly. Always keep your encryption key safe.
Losing the key means you cannot decrypt your data. Never share or commit `secret.key`.

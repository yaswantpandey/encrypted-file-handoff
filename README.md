# Encrypted File Handoff

Package a small file with a random Fernet key and a reader-enforced expiry time.

## Quick start

Use Python 3.12 or later. Install the dependencies in a virtual environment. These examples use the Windows Python launcher. On Linux and macOS, replace `py` with `python3`.

```powershell
git clone https://github.com/yaswantpandey/encrypted-file-handoff.git
cd encrypted-file-handoff
py -m pip install -r requirements.txt
py main.py pack README.md example.share --hours 24
py main.py unpack example.share received.md
```

The first command prints a transfer key once. Send the package and key through separate private channels. The recipient runs the second command, enters the key at the hidden prompt and checks the restored file. Use a new output path for each command.

## Working with the results

Plaintext is limited to 16 MiB. Choose 1–720 hours for the reader lifetime. Expiration relies on the local clock and this reader. Anyone with the key can keep a copy or use a different reader.

## Tests

Run the tests from the repository root.

```powershell
py -B -m unittest discover -v
```

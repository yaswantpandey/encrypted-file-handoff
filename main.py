"""Package a small file for encrypted handoff. Send its random key separately."""
import argparse
import getpass
import time
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken

LIMIT = 16 * 1024 * 1024
MAGIC = b"SHARE1"


def read_limited(path, limit):
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError("File exceeds the size limit.")
    return data


def pack(data, hours):
    if not 1 <= hours <= 720:
        raise ValueError("Choose a lifetime between 1 and 720 hours.")
    key = Fernet.generate_key()
    expires = int(time.time()) + hours * 3600
    message = MAGIC + expires.to_bytes(8, "big") + data
    return Fernet(key).encrypt(message), key.decode("ascii")


def unpack(token, key):
    try:
        message = Fernet(key.encode("ascii")).decrypt(token)
    except (ValueError, InvalidToken):
        raise ValueError("Wrong key or damaged package.") from None
    if not message.startswith(MAGIC) or not 14 <= len(message) <= LIMIT + 14:
        raise ValueError("Invalid package.")
    if int.from_bytes(message[6:14], "big") <= time.time():
        raise ValueError("This package has expired.")
    return message[14:]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["pack", "unpack"])
    parser.add_argument("source", type=Path, help="Up to 16 MiB of plaintext")
    parser.add_argument("output", type=Path, help="Must be a new file")
    parser.add_argument("--hours", type=int, default=24, help="Reader lifetime for pack (default 24)")
    args = parser.parse_args()
    if args.action == "pack":
        result, key = pack(read_limited(args.source, LIMIT), args.hours)
    else:
        key = getpass.getpass("Transfer key: ").strip()
        result = unpack(read_limited(args.source, LIMIT * 2), key)
    with args.output.open("xb") as stream:
        stream.write(result)
    print("Wrote", args.output)
    if args.action == "pack":
        print("Send this key through a separate private channel. Keep it out of logs.")
        print(key)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as error:
        raise SystemExit(f"Error: {error}") from None
    except (EOFError, KeyboardInterrupt):
        raise SystemExit("Cancelled.") from None

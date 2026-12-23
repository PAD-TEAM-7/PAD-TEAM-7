"""Write deploy/.env from deploy/.env.example with a fresh random value for every change_me.

    python deploy/generate-env.py           # create deploy/.env (refuses to overwrite)
    python deploy/generate-env.py --force   # replace it: rotates every secret

Rotating secrets on an existing deployment changes the database passwords Compose passes in,
so remove its volumes first (docker compose -f deploy/docker-compose.yml down -v).
Standard library only; works the same on Windows, macOS and Linux.
"""
import argparse
import base64
import re
import secrets
import sys
from pathlib import Path

DEPLOY = Path(__file__).resolve().parent
EXAMPLE = DEPLOY / ".env.example"
TARGET = DEPLOY / ".env"
PLACEHOLDER = re.compile(r"^(?P<key>[A-Z][A-Z0-9_]*)=change_me\s*$")


def value_for(key):
    if key == "BROKER_DATA_KEY":
        return base64.b64encode(secrets.token_bytes(32)).decode()
    return secrets.token_hex(32)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--force", action="store_true", help="overwrite an existing deploy/.env")
    args = parser.parse_args()
    if TARGET.exists() and not args.force:
        sys.exit(f"{TARGET} already exists; pass --force to replace it (see --help first).")
    lines, generated = [], []
    for line in EXAMPLE.read_text(encoding="utf-8").splitlines():
        match = PLACEHOLDER.match(line)
        if match:
            line = f"{match['key']}={value_for(match['key'])}"
            generated.append(match["key"])
        lines.append(line)
    TARGET.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"Wrote {TARGET} with {len(generated)} generated secrets:")
    print("  " + ", ".join(generated))


if __name__ == "__main__":
    main()

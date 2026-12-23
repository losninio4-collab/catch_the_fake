# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Print the SHA-256 commitment hash of a "Catch the fake" key file.

The JSON is parsed and serialized again in one canonical form, so line endings,
indentation and field order do not change the hash. Any change of content does,
so reveal the very same file that was hashed, not a retyped copy.

Usage:
  uv run keyhash.py KEY.json      -> 64 hex characters
  uv run keyhash.py --selftest    -> run the built-in checks
"""
import argparse
import hashlib
import json
import os
import sys
import tempfile


def canonical(obj) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def key_hash(path: str) -> str:
    # utf-8-sig also accepts files that Windows tools saved with a BOM.
    with open(path, encoding="utf-8-sig") as f:
        obj = json.load(f)
    return hashlib.sha256(canonical(obj).encode("utf-8")).hexdigest()


def selftest() -> int:
    key = {"round": 1, "faker": "agent-a", "topic": "כסף", "nonce": "0" * 32,
           "fakes": [{"id": 1, "type": "year", "fake": "It opened in 1700.",
                      "truth": "It opened in 1694.", "source": "made up"}]}
    changed = json.loads(json.dumps(key))
    changed["fakes"][0]["truth"] = "It opened in 1695."
    pretty = json.dumps(key, ensure_ascii=False, indent=2)
    reordered = json.dumps(dict(reversed(list(key.items()))), ensure_ascii=False)
    files = {
        "lf": pretty.encode("utf-8"),
        "crlf": pretty.replace("\n", "\r\n").encode("utf-8"),
        "bom": b"\xef\xbb\xbf" + pretty.encode("utf-8"),
        "reordered": reordered.encode("utf-8"),
        "escaped": json.dumps(key, ensure_ascii=True).encode("utf-8"),
        "changed": json.dumps(changed, ensure_ascii=False, indent=2).encode("utf-8"),
    }
    hashes = {}
    with tempfile.TemporaryDirectory() as folder:
        for name, data in files.items():
            path = os.path.join(folder, name + ".json")
            with open(path, "wb") as f:
                f.write(data)
            hashes[name] = key_hash(path)

    checks = [(f"{name} gives the same hash as lf", hashes[name] == hashes["lf"])
              for name in ("crlf", "bom", "reordered", "escaped")]
    checks.append(("one changed character gives a different hash",
                   hashes["changed"] != hashes["lf"]))
    for label, ok in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {label}")
    return 0 if all(ok for _, ok in checks) else 1


def main() -> int:
    p = argparse.ArgumentParser(description="Canonical SHA-256 of a key file.")
    p.add_argument("file", nargs="?", help="key JSON file (UTF-8)")
    p.add_argument("--selftest", action="store_true", help="run the built-in checks")
    args = p.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if args.selftest:
        return selftest()
    if not args.file:
        p.error("give a key file, or --selftest")
    try:
        print(key_hash(args.file))
    except (OSError, ValueError) as e:  # ValueError covers bad UTF-8 and bad JSON
        print(f"error: the key must be a valid UTF-8 JSON file: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Compare how a bash wrapper and a dotenv-parsing app see the same file.

Usage:
    scripts/verify-env-handoff.py [ENV_FILE]

Default ENV_FILE is ./.env

Prints one row per key with the value LENGTH each reader sees, and exits
non-zero if any reader disagrees. Secret values are never printed -- only
lengths and the classes of shell-special characters present.
"""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

SHELL_SPECIALS = "$`\\\"'!#&*()[]{}<>|; "


def parse_like_dotenv(path: Path) -> dict:
    """Parse a .env the way a naive app-side reader would."""
    vals = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        s = line.strip()
        if not s or s.startswith("#") or "=" not in s:
            continue
        key, value = s.split("=", 1)
        value = value.strip()
        if len(value) >= 2 and value[0] in ('"', "'") and value[-1] == value[0]:
            value = value[1:-1]
        vals[key.strip()] = value
    return vals


def bash_export_len(bash: str, env_file: Path, key: str) -> int:
    """Length of $key after `set -a; source env_file` in a clean bash env."""
    code = 'set -a; . "$1" >/dev/null 2>&1; set +a; printf "%s" "${!2-}"'
    try:
        r = subprocess.run(
            [bash, "-c", code, "_", str(env_file), key],
            capture_output=True,
            text=True,
            env={"PATH": "/usr/bin:/bin", "HOME": os.environ.get("HOME", "")},
        )
    except Exception:
        return -1
    return len(r.stdout)


def main() -> int:
    env_file = Path(sys.argv[1] if len(sys.argv) > 1 else "./.env").expanduser()
    if not env_file.is_file():
        print(f"verify-env-handoff: no such file: {env_file}", file=sys.stderr)
        return 2

    bash = shutil.which("bash") or "/bin/bash"
    parsed = parse_like_dotenv(env_file)

    print(f"file: {env_file}")
    print(f"{'KEY':<32} {'BASH':>6} {'PARSER':>7}  STATUS")
    print("-" * 60)

    bad = False
    for key, value in parsed.items():
        b_len = bash_export_len(bash, env_file, key)
        p_len = len(value)
        ok = b_len == p_len
        if not ok:
            bad = True
        status = "OK" if ok else "MISMATCH"
        print(f"{key:<32} {b_len:>6} {p_len:>7}  {status}")

        specials = sorted({c for c in value if c in SHELL_SPECIALS})
        if specials:
            classes = " ".join(f"{c!r}" for c in specials)
            print(f"{'':<32} {'':>6} {'':>7}  shell-special in value: {classes}")

    if bad:
        print(
            "\nA MISMATCH means the bash wrapper exports a different value than the\n"
            "file contains. Single-quote the affected values in the dotenv file:\n"
            "  KEY='value'   (bash treats $ and other specials literally)",
            file=sys.stderr,
        )
        return 1

    print("\nAll readers agree.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

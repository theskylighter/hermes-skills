# Handing credentials from a shell wrapper to the app

A wrapper that exports credentials for a subprocess usually does it by
sourcing a dotenv file in bash:

```bash
if [ -f "$PROJECT_ROOT/.env" ]; then
    set -a
    source "$PROJECT_ROOT/.env"
    set +a
fi
```

The app then reads them from `os.environ` (often falling back to reading the
same file in Python). Two independent parsers now see the same file, and they
disagree whenever the value contains a character bash treats specially.

## The failure mode

A double-quoted dotenv value containing `$` is expanded by bash at `source`
time. The expansion target does not exist, so the value collapses to the
empty string:

```bash
# .env
CAPTIVE_PORTAL_PASSWORD="pa$$word"
```

| Reader | Value length |
|---|---|
| Python parsing the file directly | 8 (correct) |
| bash `source` then `$VAR` | 0 (broken) |

The wrapper exports the empty value, so the app's environment-preferred
reader returns empty. A file fallback does **not** save it: `os.environ` is
checked before the file, so the bad export shadows the good file value. The
app reports "credentials not configured" while the `.env` file is visibly
correct — which reads like a config problem and sends you editing the wrong
layer.

## Fix

Single-quote the values in the dotenv file. Bash treats everything inside
single quotes literally, and the naive dotenv parsers used by these apps
strip the surrounding quotes:

```bash
CAPTIVE_PORTAL_USERNAME='YOUR_USERNAME'
CAPTIVE_PORTAL_PASSWORD='pa$$word'
```

If a value must contain a single quote itself, single quoting cannot
express it — either switch that value to a double-quoted form with the `$`
escaped, or move the value out of the dotenv file and inject it from a
secret store that the app reads directly.

## Verify both readers, by length

Never print the values. Compare lengths, which is enough to detect a
mismatch and leaks nothing:

```bash
# what the wrapper exports
bash -c 'set -a; . ./.env; set +a; printf "%s %s\n" "${#VAR_A}" "${#VAR_B}"'

# what the app's own reader sees
python3 - <<'PY'
from pathlib import Path
for line in Path('.env').read_text(encoding='utf-8-sig').splitlines():
    s = line.strip()
    if s and not s.startswith('#') and '=' in s:
        k, v = s.split('=', 1)
        v = v.strip()
        if len(v) >= 2 and v[0] in ('"', "'") and v[-1] == v[0]:
            v = v[1:-1]
        print(k.strip(), len(v))
PY
```

`scripts/verify-env-handoff.py` does both and prints a single comparison
table.

## Prefer not shelling out at all

Where the app already reads the dotenv file itself, the cleanest fix is to
delete the `source` block from the wrapper rather than quote around the
problem. Shelling out to bash to read a file is what introduces the second
parser in the first place. Keep the `source` block only when the wrapper
genuinely needs the values itself.

## Check the live process, not just the file

The repaired file proves nothing about the running service. Confirm the
exported value reached the process:

```bash
PID=$(pgrep -f "src/<app>\.py" | head -1)
tr '\0' '\n' < /proc/$PID/environ | grep -E '^CAPTIVE_PORTAL_' \
  | sed -E 's/=(.*)/=<len &>/'
```

Print the length, never the secret. A length of `0` where a length of `8`
is expected is the whole bug, visible in one line.

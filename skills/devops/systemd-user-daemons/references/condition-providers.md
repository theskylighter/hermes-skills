# Reading the condition a gate wrapper evaluates

A "gate" wrapper decides whether to run the real payload based on some
machine state — the active network SSID, a battery level, a connected
device, a time window. This file covers reading that state correctly.

## Active WiFi SSID (NetworkManager)

Get the SSID of the *currently associated* network:

```bash
nmcli -t -f active,ssid dev wifi
```

Output is terse (`:`-separated, no header). The active row starts with
`yes:`; everything else is `no:`. To extract just the active SSID:

```bash
nmcli -t -f active,ssid dev wifi | grep '^yes:' | cut -d: -f2- | head -n1
```

Use `cut -d: -f2-` (field 2 to end), not `-f2` — SSIDs legally contain
colons, and `-f2` truncates them.

### nmcli terse-mode escaping

`nmcli -t` escapes special characters in values. A literal colon becomes
`\:`, and a literal backslash becomes `\\`. Unescape before comparing
against an allowlist, or SSIDs containing either character will never
match:

```bash
| sed -e 's/\\:/:/g' -e 's/\\\\/\\/g'
```

### Field-escaping caveat

NetworkManager's terse output can also escape `:` as `\:` *and* apply
its own escape rules to the field separator. A robust alternative that
avoids terse parsing entirely:

```bash
nmcli -g GENERAL.CONNECTION dev wifi | head -n1   # connection profile name
```

For an SSID specifically, this avoids the escaping problem:

```bash
nmcli -t -f GENERAL.CONNECTION,ACTIVE dev wifi
```

## Matching against an allowlist file

Exact-match only — no globbing, no case folding. SSIDs are
case-sensitive, and a prefix match will authenticate on the wrong
network:

```bash
grep -Fxq -- "$ssid" < <(
  grep -v '^[[:space:]]*#' "$CONFIG" \
    | sed 's/^[[:space:]]*//;s/[[:space:]]*$//' \
    | grep -v '^$'
)
```

- `-F` fixed string, so a dot or bracket in the SSID is literal.
- `-x` whole line, so `TP-LINK` does not match `TP-LINK_F0389E`.
- `--` ends option parsing, so an SSID beginning with `-` is not read as
  a flag.
- Strip comments and surrounding whitespace so the file stays hand-editable.

## Other providers

| Need | Command |
|---|---|
| Active device list | `nmcli -t -f device,state dev` |
| Ethernet / all devices | `ip -brief addr show` |
| Default route iface | `ip route get 1.1.1.1` |
| Battery level | `cat /sys/class/power_supply/BAT0/capacity` |
| USB devices | `lsusb` |
| Bluetooth connected | `bluetoothctl devices Connected` |

Read `/sys` directly for hardware state where possible — it needs no
parsing, no D-Bus round-trip, and no external binary.

## Testing a gate

Exercise **both** branches before declaring the gate correct:

```bash
# Non-matching branch
./gate.sh --check
printf 'actual-current-ssid\n' > /tmp/test-ssids
HOME_GATE_CONFIG=/tmp/test-ssids ./gate.sh --check   # expect WOULD_RUN
```

A dry run against the live machine only ever exercises whichever branch
the current state happens to be in. Force the other branch with a
temporary config file.

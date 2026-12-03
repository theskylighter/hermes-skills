# systemd failure status codes

The `status=NNN/REASON` field from `systemctl --user status` names the phase
where startup failed. Read it before opening the script — it is the fastest
path to the root cause.

| Status | Reason | Meaning | Where to look |
|---|---|---|---|
| 200 | CHDIR | `WorkingDirectory=` does not exist | Unit file `WorkingDirectory=` |
| 203 | EXEC | `ExecStart=` binary not found or not executable | Unit file `ExecStart=`; also a stale virtualenv/interpreter path |
| 204 | INVOKE | `ExecStart=` ran but could not be invoked (format/permission) | Exec path, shebang, exec bit |
| 209 | STDOUT | `StandardOutput=`/`StandardError=` target could not be opened | The `append:`/`file:` path — usually a missing parent dir |
| 210 | CHDIR (drop-in) | drop-in sets an invalid working directory | drop-in file |
| 226 | NSYNC | namespace setup failed | unit hardening directives |
| 217 | USER | the unit's `User=` does not exist | `User=`/`Group=` |

## Why the phase matters

A unit can fail at STDOUT **before** `ExecStart` is ever spawned. So:

- The script may be perfectly correct, and
- the journal may show zero lines of script output, and
- the app's own log may be untouched since long before the break.

Reading the script first wastes time and can produce a false conclusion
("the script is fine") that sends you looking in the wrong layer.

## Common trap: 209/STDOUT

`StandardOutput=append:/path/to/log` does **not** create the parent
directory. If the directory was removed or renamed, the unit fails with
209/STDOUT and the process never starts. The error text is the giveaway:

```
Failed to set up standard output: No such file or directory
Failed at step STDOUT spawning /bin/bash: No such file or directory
```

A 209/STDOUT burst with a script that logs nothing usually means the log
directory is gone — not that the script is broken.

## Confirming a loop vs. a one-off failure

```bash
systemctl --user show <unit> -p NRestarts
journalctl --user -u <unit> --no-pager | grep -c "Failed at step"
```

`NRestarts` in the thousands with `Restart=always` and a short
`RestartSec` is a storm. Find the first occurrence to establish when the
break started:

```bash
journalctl --user -u <unit> --no-pager | grep -m1 "Failed at step"
```

## Statuses that never appeared

`ActiveState=active` with a climbing `NRestarts` means it starts, fails,
and is restarted — "active" alone does not mean healthy. Always pair
`ActiveState` with `NRestarts` and `SubState`.

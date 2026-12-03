---
name: systemd-user-daemons
description: "Repair local systemd user daemons and their wrappers."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [systemd, user-services, daemons, wrappers, troubleshooting, restart-storm, devops]
    related_skills: [systematic-debugging, desktop-activity-telemetry]
---

# Systemd User Daemons

## Support files

- `references/failure-status-codes.md` — status-code → failure-phase map.
- `references/condition-providers.md` — reading the state a gate evaluates
  (active SSID, nmcli terse-mode escaping, exact-match allowlists).
- `references/credential-handoff.md` — bash `source` vs dotenv parsing
  disagreement, and verifying both readers by value length.
- `references/endpoint-discovery.md` — locating the endpoint a payload
  actually talks to: the discovery ladder, OPEN/refused/timeout triage, and
  comparing a login client against a live portal form contract.
- `scripts/verify-env-handoff.py` — compares how a bash wrapper and a
  dotenv-parsing app see the same file, by value length only.
- `scripts/probe-endpoints.py` — bounded port probe + redirect-following
  GET, used to find where a service actually moved.
- `templates/conditional-gate-wrapper.sh` — skeleton gate wrapper with an
  overridable project root, loud failure on a missing payload, internal
  polling, and log rotation.

## When to Use

A local background service on this machine misbehaves: never sends its
notifications, never writes its state file, spins at 100% CPU, or appears in
`systemctl --user list-units` but produces nothing. Applies to systemd
**user** units (`systemctl --user`) and the wrapper scripts they exec — not to
system units under `sudo systemctl`.

## Standing rules

**Read the failure phase before the fix.** systemd's exit status encodes
*where* startup failed, and that determines the fix without any guessing.
`209/STDOUT` means the `StandardOutput=`/`StandardError=` append target could
not be opened; `203/EXEC` means the `ExecStart=` binary is missing; `200/CHDIR`
means `WorkingDirectory=` is missing. A unit can fail at STDOUT *before* the
script ever runs, so "the script looks fine" and "the service never starts"
are compatible — read the status code before reading the script. Full map in
`references/failure-status-codes.md`.

**A conditional gate in front of the payload is a candidate cause of "it
doesn't run", not a feature to harden.** When the user reports a daemon not
running on their *current* state, and the unit execs a gate that filters on
that very state, the gate's condition is the prime suspect — an allowlist
that no longer lists the user's actual value. Repairing the gate's plumbing
while it still refuses to fire reproduces the symptom exactly. Compare the
gate's condition against the user's live state *before* hardening the gate,
and offer to disable it outright: removing the drop-in
(`~/.config/systemd/user/<unit>.service.d/`) and reloading drops the filter,
and `systemctl --user show <unit> -p DropInPaths` should come back empty.

**Fix every hardcoded path — in the unit AND in the wrapper.** A wrapper
script usually re-declares the project root independently of the unit, so
correcting only the unit leaves a second dead path that surfaces later as a
silent no-op. Grep both before declaring the repair done:
```bash
grep -rn "<old-path-fragment>" ~/.config/systemd/user/ ~/.local/bin/ ~/.local/share/
```

**Never use `Restart=always` as a polling mechanism.** A wrapper meant to
re-evaluate a condition periodically and then exit gets restarted every
`RestartSec`; a condition that stays false turns the unit into a restart
storm — thousands of spawns, each burning a process slot and a journal line.
Have the wrapper poll internally and stay resident; let `Restart=always` mean
"the process died unexpectedly", not "check again".

**Add a start-limit guard to any always-restarting unit.** `StartLimitIntervalSec`
plus `StartLimitBurst` converts an unbounded storm into a unit that stops and
reports a failed start, which is diagnosable:
```ini
[Unit]
StartLimitIntervalSec=300
StartLimitBurst=10
```

**Verify the interpreter the service will actually use, not the one on your
PATH.** The agent shell's `python3` may be a bundled or virtualenv interpreter
with its own site-packages, while a systemd user unit resolves `python3` from
the user manager's PATH. A dependency that imports fine in the agent shell
can fail in the unit:
```bash
systemctl --user show-environment | grep '^PATH='
env -i PATH="$(systemctl --user show-environment | grep '^PATH=' | cut -d= -f2-)" python3 -c "import <module>"
```

**Prefer file-level verification over shell probes.** Path existence, package
presence, and log content are answerable with read/search tools that return
instantly. Shell probes can stall for minutes on an approval prompt, and the
answer is usually already in the filesystem. Reach for a shell command only
when you need to *change* state or the answer genuinely requires execution.

**Liveness is not correctness.** A unit that is `active (running)` and
writing confident log lines can be carrying an empty credential, a stale
endpoint, or a condition that never fires. Verify the payload the process
is actually holding — read the live process's environment
(`tr '\0' '\n' < /proc/<pid>/environ`) and compare value *lengths*, never the
values — not just that the process spawned. A daemon that idles because "the
network is up" never exercises the broken path, so a green log can conceal a
latent failure indefinitely.

**A shell wrapper that `source`s a dotenv hands credentials to the app
through bash, and bash expands `$` inside double-quoted values.** A password
containing `$` is exported as an empty string while the same file reads
correctly in Python — the app then reports "not configured" even though the
file is fine, and an env-var-preferred reader lets the mangled export shadow
the good file value. Single-quote dotenv values, and verify the value
survives both readers. See `references/credential-handoff.md` and
`scripts/verify-env-handoff.py`.

**Report the repair as evidence, not as intent.** Quote what changed and what
the running state now reads (`ActiveState`, `SubState`, `NRestarts`). A unit
that is `active (running)` with `NRestarts=0` after a settle window is
repaired; a unit that merely *starts* is not.

## Diagnostic procedure

1. **Status and restart count**
   ```bash
   systemctl --user status <unit> --no-pager
   systemctl --user show <unit> -p ActiveState -p SubState -p NRestarts \
     -p ExecStart -p WorkingDirectory -p StandardOutput
   ```
   `NRestarts` in the thousands means a crash loop; `status` only shows one
   iteration of it.

2. **Journal, oldest-first, to find when the loop began**
   ```bash
   journalctl --user -u <unit> --no-pager | head -40
   journalctl --user -u <unit> --no-pager | grep -m3 "Failed at step\|Failed to set up"
   ```
   The first failing line names the phase; its timestamp separates "this unit
   was always broken" from "it broke when something changed".

3. **Read the unit and every drop-in** — `systemctl --user cat <unit>` shows
   the effective set including `*.service.d/*.conf` overrides. A drop-in that
   resets `ExecStart=` fully replaces the unit's own `ExecStart`.

4. **Read the wrapper the unit execs**, and its config, before changing
   anything.

5. **Check what the app itself last did** — its own log (not the journal)
   shows whether it ever worked. A service that logged success before the
   break points the repair at paths/config, not logic.

6. **Repair, then reload and restart**
   ```bash
   systemctl --user daemon-reload
   systemctl --user reset-failed <unit>
   systemctl --user restart <unit>
   ```

7. **Settle and verify** — wait at least two restart intervals, then confirm
   `NRestarts` has not climbed and the app's state file or log shows forward
   progress.

## Wrapper script conventions

- **Resolve the project root from an environment variable with a hardcoded
  default.** A wrapper that dies on a moved project directory takes the
  service down silently; one that reads `${VAR:-default}` can be repointed
  without editing code.
- **Fail loudly when a required file is missing** — print the expected path to
  stderr and exit non-zero, so the restart counter exposes the break instead
  of hiding it behind a clean exit.
- **Ship a dry-run and a `--check` mode** so the condition can be evaluated
  without side effects. Exercise the *matching* branch with a temp config too
  — a dry run only ever exercises the branch the current state happens to be
  in.
- **Rotate the wrapper's own log.** A polling wrapper appends a line per
  cycle; without a size cap the log grows without bound.

See `templates/conditional-gate-wrapper.sh` for a known-good skeleton,
`references/condition-providers.md` for how to read the condition itself
(network SSID, etc.), and `references/credential-handoff.md` for handing
credentials from a shell wrapper to the app without mangling them.

## Pitfalls

- **Do not stop at "the service is enabled".** `systemctl --user is-enabled`
  only reports that a symlink exists; it says nothing about whether the unit
  starts.
- **A unit file in `~/.config/systemd/user/` is not the unit in effect if a
  drop-in exists.** `systemctl --user cat` is the ground truth.
- **A hardcoded target endpoint goes stale silently when the network
  changes.** A daemon pointed at an address in a subnet you have left still
  reports healthy while its real work path is unreachable, because that path
  only executes when a trigger fires. Check the target is still valid on the
  *current* network, and prefer making it configurable over editing it in
  place.
- **One timed-out request does not prove a host is unreachable.** A single
  failed probe to one host:port says only that that endpoint did not answer;
  captive portals and admin UIs often live on a non-default port behind a
  redirect to a different port and scheme. Classify every probe as OPEN
  (listening), refused (host alive, nothing there) or timeout (filtered) —
  they are different diagnoses, and only the third suggests absence. Before
  telling the user a dependency is gone, walk the discovery ladder in
  `references/endpoint-discovery.md`; use `scripts/probe-endpoints.py`.
- **A portal returning HTTP 200 on a rejected login is still a rejection.**
  Status-code checks report a false success. Read the response's visible
  text — the failure message is rendered into the page, not the status line.
- **A login client encodes a form contract that upgrades invalidate
  silently.** URL, scheme, port, field names, CSRF token and session cookie
  all change together; the server ignores unknown fields and re-renders the
  form with 200. Compare the client against the live `<form>` scraped from
  the real endpoint rather than from memory. See
  `references/endpoint-discovery.md`.
- **Do not rewrite the user's own script to fit a contract you discovered.**
  When the user owns the payload, add a wrapper or a separate client
  alongside it and leave their repo byte-identical; verify with
  `git status` and `git diff` that nothing tracked changed.
- **Keep the working tree clean and say what you touched.** Config files
  outside git (`.env`, `~/.config/` allowlists, unit drop-ins) are fair game
  and often are the real fix; tracked source is not. Back up a file before
  rewriting it and report every path you modified, so the user can revert
  the one they disagree with.
- **Environment-dependent failures are the user's to fix, not the agent's to
  encode.** Record the *repair* — the corrected path, the restored
  environment, the config key. Never a standing claim that a tool or path
  does not work.

## Related

- `systematic-debugging` — the general root-cause discipline this applies.
- `desktop-activity-telemetry` — a sibling local daemon with its own
  verification rules.

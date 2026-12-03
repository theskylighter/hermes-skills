---
name: rea-reverse-engineering
description: "Use when reverse-engineering apps or binaries with REA."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [Reverse-Engineering, MCP, REA, Electron, asar, Native-Analysis]
    related_skills: [opencode, claude-code, codex]
---

# REA (Reverse Engineer Anything)

npm package `rea-agents` (GitHub: morluto/rea): one CLI + MCP server for static RE of JS/Electron apps (.asar), web bundles, APKs, PE/.NET, WASM, EVM bytecode, firmware, and native ELFs. JS/Electron/web/PE paths need **no decompiler**; native ELF analysis needs an engine provider: Ghidra (`GHIDRA_INSTALL_DIR`), Hopper (`HOPPER_LAUNCHER_PATH`), or IDA.

## When to Use

- User asks to reverse-engineer / inspect / decompile an app, website, APK, PE/.NET, or native ELF on this system.
- User wants REA (morluto/rea) set up, or wired into an agent (OpenCode, Claude Code, Codex) as an MCP server.
- Discovering RE targets (Electron `.asar`s, native ELFs) already installed locally.

## Install (verified path)

1. Use a **permanent** install dir, e.g. `~/.local/share/rea`. Never install into the ephemeral scratch dir (`~/.hermes/cache/scratch`) — it is pruned after 24h idle and the MCP command path embedded in agent configs would break.
2. Pin the npm project root first: write `package.json` (`{"name":"rea","private":true}`) in that dir, then `npm install rea-agents`. npm walks up the tree for the project root; without a local package.json it resolves to ~ and fails with EACCES writing ~/node_modules.
3. Smoke-test: `node_modules/.bin/rea inspect-artifact <some-asar> </dev/null` — returns an evidence bundle (YAML-ish), exit 0. `rea doctor` also works; `healthy:false` with ghidra/hopper `missing_analysis_engine` is EXPECTED here and only blocks native targets.

## Pitfall: no-arg invocation hangs

`rea` with no subcommand (or via the `rea-agents` alias) starts the MCP stdio server and blocks on stdin forever. Always pass a subcommand, and redirect stdin (`</dev/null`) when probing so a hung call can't stall the session.

## Register with OpenCode (verified)

```bash
cd ~/.local/share/rea
node_modules/.bin/rea setup --client opencode --dry-run --yes </dev/null   # review plan first
node_modules/.bin/rea setup --client opencode --yes </dev/null             # apply
```

- Edits `~/.config/opencode/opencode.jsonc`: adds `mcp.rea` (command array pointing at the installed `rea mcp`), preserves unrelated config, writes a `.rea.backup`.
- Also installs the bundled REA skill to `~/.agents/skills/reverse-engineer-anything` (agent-facing workflow instructions).
- After registering, re-run setup from the new install dir if the path moved — the registered command array embeds the absolute path.
- Same flags work for other clients: `--client claude-code`, `--client codex`, `--all-detected` (detects installed agents, e.g. Antigravity).

## Run

- Via OpenCode (not on PATH — binary is `~/.opencode/bin/opencode`, v1.18.x):
  `~/.opencode/bin/opencode run "Use the REA MCP to reconstruct how X works in <target>. Give code paths with evidence."`
- Direct CLI subcommands (fast, no agent needed): `inspect-artifact` (any format incl. asar), `analyze-javascript-application`, `inspect-electron-page`, `analyze-web-bundle` / `capture-browser-scenario` (Playwright), `inspect-android-package` / `inspect-android-method`, `inspect-managed-members` (PE), `inspect-macho`, `inspect-evm-interface`, `inspect-binary-layout`. Global: `--format toon|json|yaml|md`, `--schema`, `--filter-output`.

## Case studies catalog (awesome-REA-cases)

The repository `songshikang0111/awesome-REA-cases` indexes 300+ real-world AI reverse engineering cases (games, hardware, apps, algorithms). Check it to match target architectures to proven RE workflows (e.g., `flutter-aot.md` for Flutter apps, `notion-clipboard.md` for Electron IPC).

## Android APK analysis & pitfalls

1. **JADX MCP dependency**: REA's `inspect-android-package` and `inspect-android-method` do NOT bundle or auto-install JADX. They require setting `REA_JADX_MCP_JAR=/path/to/jadx-headless-mcp-0.7.1.jar` explicitly.
2. **Split APKs (Android App Bundles)**: Modern apps (e.g. WiZ v2 / `com.wizconnected.wiz2`) are split into `base.apk` (assets, manifests, DEX wrappers) and architecture splits (e.g., `split_config.arm64_v8a.apk`). Inspect `pm path <package>` on the device to get all parts.
3. **Flutter Apps (`flutter-aot.md`)**: Check for `assets/flutter_assets/`. In Flutter apps, core business logic, API endpoints, and protocol routines do not live in DEX bytecode; they are compiled to native AOT binaries inside `split_config.<arch>.apk!lib/<arch>/libapp.so`. Decompiling DEX will only show the Flutter Android host engine shell.
4. **Wireless ADB transfers**: Multi-megabyte APK pulls over wireless ADB will time out or go `offline` / `No route to host` if the phone screen locks or power-saving drops the Wi-Fi socket. Use physical USB or keep the screen awake during large transfers.

## Embedded & IoT Network Target Discovery

When given an IP target on the local subnet (e.g. `192.168.1.x`):
1. **Never guess the device type from previous sessions**: Run ARP/neighbor lookup (`ip neigh show <IP>`) and check the MAC OUI to identify the actual manufacturer (e.g., Dahua vs Espressif/Signify).
2. **Scan service boundaries**: Test port 80/443 (HTTP), 554 (RTSP video), and proprietary ports (e.g., 25001 for Dahua/CP Plus SDK, 38899 UDP for WiZ).
3. **Inspect web client metadata**: On embedded web interfaces (like Dahua/CP-Plus Web 3.0), pull frontend bootstrap scripts (`projectPath.js`, `cap.js`, `pluginVersion.js`). `cap.js` directly reveals device model (`devType`), stream capabilities (`streamCap`), RTSP ports, and audio talkback types without authentication.
4. **Digest Authentication on RTSP/CGI**: Embedded camera platforms frequently return 401 Unauthorized with Digest realm containing the MAC address. Use FFmpeg with TCP transport (`-rtsp_transport tcp`) for reliable frame extraction once credentials are provided.

## Target discovery on this system

```bash
find /opt ~ -xdev -iname '*.asar' 2>/dev/null | grep -v node_modules   # Electron apps
find ~ /opt /tmp /mnt -xdev -iname '*.apk' 2>/dev/null                # APKs
```

Known asar targets at setup time (versions drift — re-run find): Obsidian `~/.config/obsidian/obsidian-*.asar` (~27M, best first target: static, user knows it well to sanity-check findings), Antigravity `~/Applications/Antigravity/resources/app.asar` (~2M), Deskreen CE `/opt/Deskreen CE/resources/app.asar` (~106M), Postman `/opt/Postman`. Native ELFs for later (need Ghidra): `/usr/local/bin/{cloudflared,ollama,vicinae}`, snap firefox/sublime_text.
